"""Public factor input and research-vintage normalization; no repository dependency."""
import csv
import io
import re
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd


def read_french(path, before="1990-01-01"):
    cutoff = pd.Timestamp(before).strftime("%Y%m%d")
    records=[]
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.lower().endswith('.csv'))
        for row in csv.reader(io.StringIO(z.read(name).decode("utf-8-sig"))):
            if len(row) != 5 or not re.fullmatch(r"\d{8}", row[0].strip()): continue
            d=row[0].strip()
            # Filter before converting any post-cutoff numeric values.
            if d >= cutoff: continue
            values=[float(s) for s in row[1:]]
            if any(v <= -99 for v in values): raise ValueError("Missing factor sentinel")
            records.append([pd.to_datetime(d,format="%Y%m%d")]+[v/100 for v in values])
    df=pd.DataFrame(records,columns=['date','market','smb','hml','rf']).set_index('date')
    if df.empty or not df.index.is_monotonic_increasing or df.index.has_duplicates:
        raise ValueError("Invalid source ordering")
    return df


def features(df):
    """At date t, every feature ends at previous source observation t-1."""
    values={}
    for name in ('market','smb','hml'):
        past=df[name].shift(1)
        values[name+'_lag1']=past
        values[name+'_lag2']=df[name].shift(2)
        values[name+'_lag5']=df[name].shift(5)
        values[name+'_mean5']=past.rolling(5,min_periods=5).mean()
        values[name+'_mean20']=past.rolling(20,min_periods=20).mean()
        values[name+'_vol20']=past.rolling(20,min_periods=20).std(ddof=0)
    return pd.DataFrame(values,index=df.index)


def _xlsx_values(path):
    """Read source cached scalar cells, without editing the downloaded workbook."""
    ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(path) as z:
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            for node in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns):
                strings.append(''.join(t.text or '' for t in node.findall('.//m:t',ns)))
        root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        rows=[]
        for row in root.findall('m:sheetData/m:row',ns):
            result={}
            for cell in row:
                ref=re.sub(r'\d','',cell.attrib['r'])
                v=cell.find('m:v',ns)
                value=v.text if v is not None else ''
                if cell.attrib.get('t')=='s': value=strings[int(value)]
                elif cell.attrib.get('t')=='inlineStr': value=''.join(cell.itertext())
                result[ref]=value
            rows.append(result)
        return rows


def read_routput(path):
    rows=_xlsx_values(path)
    headers=rows[0]
    vintages={}
    for col,label in headers.items():
        m=re.fullmatch(r'ROUTPUT(\d{2,4})M(\d{1,2})',label)
        if not m: continue
        yr=int(m[1]); yr=(1900+yr if yr>=65 else 2000+yr) if yr<100 else yr
        month=pd.Timestamp(year=yr,month=int(m[2]),day=1)
        # Month-level evidence: make usable only at next month's start (UTC).
        available=(month+pd.offsets.MonthBegin(1)).tz_localize('UTC')
        vintages[col]=(label,available)
    out=[]
    for row in rows[1:]:
        period=row.get('A','')
        if not re.fullmatch(r'\d{4}:Q[1-4]',period): continue
        quarter=pd.Period(period.replace(':',''),freq='Q')
        for col,(label,available) in vintages.items():
            raw=row.get(col,'')
            if raw in ('','NA','N/A','#N/A'): continue
            try: value=float(raw)
            except ValueError: raise ValueError('Unexpected numeric cell '+raw)
            if not np.isfinite(value) or value<=-999: continue
            out.append({'entity_id':'US','feature':'real_output','observation_period':str(quarter),
                        'period_end':quarter.end_time.normalize().tz_localize('UTC'),
                        'available_at':available,'vintage_id':label,'value':value,
                        'availability_basis':'conservative_next_month_after_monthly_vintage'})
    frame=pd.DataFrame(out)
    if frame.empty: raise ValueError('No vintage cells decoded')
    return frame


def asof_observations(facts, decision_at, series='real_output', entity='US'):
    """Latest available vintage separately for each observation period."""
    decision=pd.Timestamp(decision_at)
    if decision.tzinfo is None: raise ValueError('UTC-aware decision timestamp required')
    required={'entity_id','feature','observation_period','available_at','value','vintage_id'}
    if not required.issubset(facts.columns): raise ValueError('Missing fact fields')
    f=facts.loc[(facts.entity_id==entity)&(facts.feature==series)].copy()
    if f.available_at.isna().any(): raise ValueError('Unknown availability is not eligible')
    f['available_at']=pd.to_datetime(f.available_at,utc=True)
    if f.duplicated(['observation_period','available_at']).any():
        raise ValueError('Ambiguous same-time revisions')
    f=f[f.available_at<=decision]
    return f.sort_values(['observation_period','available_at']).drop_duplicates('observation_period',keep='last')
