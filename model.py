from pathlib import Path
import openpyxl
import pandas as pd
import numpy as np
PATH = Path(__file__).with_name('Cesar_Solar_PV_Project_Finance_Investment_Case.xlsx')

def load_model():
    w = openpyxl.load_workbook(PATH, data_only=True)
    s = w['Chart Data']; a=w['Assumptions']; v=w['Valuation']; f=w['FP&A & Scenarios']; d=w['Debt Schedule']; g=w['Project Gantt']; e=w['Executive Summary']; r=w['Colombia Risk Register']
    def frame(sh, header, start, end, cols):
        return pd.DataFrame([[sh.cell(i,j).value for j in cols] for i in range(start,end+1)],columns=[sh.cell(header,j).value for j in cols])
    def val(sh,row,col=2): return sh.cell(row,col).value
    assumptions=frame(a,4,5,38,range(1,6)); inputs=dict(zip(assumptions['Assumption'],assumptions['Base case']))
    annual=frame(s,4,5,29,range(1,23)); scenarios=frame(s,33,34,38,range(1,9))
    costs=frame(s,33,34,37,[10,11]); funding=frame(a,55,56,57,[1,2]); uses=frame(a,48,49,52,[1,2]); risks=frame(r,4,5,19,range(1,8)); conditions=frame(a,63,64,76,range(1,6))
    ppa=pd.DataFrame({'price':[val(s,53,j) for j in range(3,11)],'npv':[val(s,80,j) for j in range(3,11)]})
    capm=frame(v,5,6,20,[8,9,10]); check=frame(w['Model Checks'],4,5,22,range(1,5))
    timeline=[]
    for row in range(6,18):
        for col in range(4,16):
            cell=g.cell(row,col); color=str(cell.fill.fgColor.rgb)
            if color.endswith(('246C70','C39B51')):
                q=pd.Period(str(g.cell(5,col).value).replace(' ',''),freq='Q')
                timeline.append({'Task':val(g,row,1),'Start':q.start_time,'Finish':q.end_time.normalize()+pd.Timedelta(days=1),'Type':'Milestone quarter' if color.endswith('C39B51') else 'Activity','Owner':val(g,row,2),'Gate':val(g,row,3)})
    metrics={val(e,i,1):val(e,i,2) for i in range(13,25)}
    return dict(annual=annual,scenarios=scenarios,costs=costs,funding=funding,uses=uses,risks=risks,conditions=conditions,ppa=ppa,capm=capm,checks=check,timeline=pd.DataFrame(timeline),assumptions=assumptions,inputs=inputs,metrics=metrics,real_lcoe=val(v,31,9),debt_capacity=val(d,5),debt_limit=val(d,6),debt_comparison=[val(d,41),val(d,42)],standby=val(w['Delay Stress'],5),bridge=[val(f,i) for i in range(24,29)],phase=[val(f,i,3) for i in range(37,46)],references=[(val(e,i,1),val(e,i,3)) for i in range(42,51)],initial_project=val(v,20),initial_equity=val(v,20,3))

def lcoe(data, capex, factor, opex):
    c=data['costs']['usd_per_mwh'].to_numpy(float); a=data['inputs']
    return ((c[0]+c[2]+c[3])*capex/a['CAPEX per kWdc']+c[1]*opex/a['OPEX per kWac-year'])*a['Net capacity factor']/factor

def delay_npv(data, months):
    a=data['inputs']; d=months/12; rate=a['Equity hurdle']; years=data['annual']['operating_year'].to_numpy(float)
    extra=(data['standby']+data['metrics']['Bank financing (debt)']*a['Debt interest'])*d
    npv=data['initial_equity']-extra/(1+rate)**d+np.sum(data['annual']['equity_cf_usd_m'].to_numpy(float)/(1+rate)**(years+d))
    return float(npv),float(extra)

def ppa_npv(data,price):
    return float(np.interp(price,data['ppa']['price'],data['ppa']['npv']))
