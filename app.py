import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import pandas as pd
from model import load_model, lcoe, delay_npv, ppa_npv, PATH

st.set_page_config(page_title='Cesar Solar | Investment Case',page_icon='☀️',layout='wide')
TEAL='#246C70'; GOLD='#C39B51'; BLUE='#5478A3'; RED='#B96B55'
@st.cache_data
def data(): return load_model()
D=data(); A=D['inputs']; M=D['metrics']; Y=D['annual']; S=D['scenarios']; B=S.iloc[0]
st.markdown('''<style>.block-container{max-width:1320px;padding-top:2rem} [data-testid="stMetric"]{border:1px solid #dce5e7;border-radius:10px;padding:13px} [data-testid="stMetricValue"]{font-size:1.75rem} </style>''',unsafe_allow_html=True)
st.sidebar.title('CESAR SOLAR PV')
st.sidebar.caption('Independent investment case · Paula Montañez')
page=st.sidebar.radio('Navigate',['Investment analysis','About & methodology'])
st.sidebar.divider(); st.sidebar.caption('All monetary values are USD equivalents at a fixed illustrative 4,000 COP/USD. Underlying economics and rates are nominal COP. No FX risk modeled.')
st.sidebar.download_button('Download financial model',PATH.read_bytes(),PATH.name,'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
def chart(fig,y=None,x=None,height=360):
    fig.update_layout(template='plotly_white',height=height,margin=dict(l=12,r=12,t=35,b=20),legend=dict(orientation='h',y=1.13),font=dict(size=12),hovermode='closest')
    if y: fig.update_yaxes(title_text=y)
    if x: fig.update_xaxes(title_text=x)
    st.plotly_chart(fig,use_container_width=True)
def money(v):return f'${v:,.2f}m'
def pct(v):return f'{v:.2%}'
def lines(cols,names,colors):
    f=go.Figure()
    for c,n,k in zip(cols,names,colors):f.add_scatter(x=Y.calendar_year,y=Y[c],name=n,mode='lines',line=dict(color=k,width=2.5))
    return f
if page=='Investment analysis':
    st.caption('RENEWABLE ENERGY  /  PROJECT FINANCE  /  FP&A')
    st.title('Cesar Solar PV | Investment & financial planning')
    st.markdown('A hypothetical **50 MWac solar plant in Colombia**. Can a developer build, finance and operate the asset while generating sufficient returns and protecting lenders against downside risk?')
    st.info('Preliminary financial screen: pass, subject to independent technical, commercial, legal and lender due diligence. No permits, PPA or financing commitments have been secured.')
    c=st.columns(4); c[0].metric('Physical CAPEX',money(M['Plant investment (CAPEX)'])); c[1].metric('Project IRR',pct(B.project_irr)); c[2].metric('Equity IRR',pct(B.equity_irr)); c[3].metric('Equity NPV',money(B.equity_npv_usd_m))
    c=st.columns(4); c[0].metric('Year 1 generation',f"{M['Year 1 generation']:.1f} GWh");c[1].metric('Minimum DSCR',f'{B.min_dscr_x:.2f}x');c[2].metric('Nominal LCOE',f"${M['Cost of energy (LCOE)']:.2f}/MWh");c[3].metric('Real LCOE',f"${D['real_lcoe']:.2f}/MWh")
    t=st.tabs(['Investment overview','Operating performance','Capital & debt','FP&A and risks','Interactive sensitivities'])
    with t[0]:
        st.subheader('Investment rationale')
        st.markdown('The base case assumes a single commercial operation date (COD), a 15-year pay-as-generated PPA covering 80% of generation, 13-year senior debt and a 25-year operating life. A single plant avoids assuming regulatory relief from fragmentation; staged commissioning is screened separately.')
        c=st.columns(3);c[0].metric('2025 solar additions','68 projects','333.87 MW');c[1].metric('Q1 2026 solar additions','55 projects','258.90 MW');c[2].metric('Q3 2026 solar additions','39 projects')
        st.caption('XM figures include distributed generation; 2026 quarters are not a full-year total. Source links on About & methodology.')
        st.subheader('Development and construction')
        chart(px.timeline(D['timeline'],x_start='Start',x_end='Finish',y='Task',color='Type',color_discrete_map={'Activity':TEAL,'Milestone quarter':GOLD},hover_data=['Owner','Gate']).update_yaxes(autorange='reversed'),height=500)
        st.caption('Illustrative dates, not guaranteed approval periods. Construction: 12 months, supported by Celsia’s announced 10–12 months for 59.7 MW in Cesar. Not a national average.')
        phases=pd.DataFrame([('PPA + merchant','2030-01-01','2045-01-01'),('Senior debt','2030-01-01','2043-01-01'),('Operations & maintenance','2030-01-01','2055-01-01'),('Merchant only','2045-01-01','2055-01-01')],columns=['Phase','Start','Finish'])
        chart(px.timeline(phases,x_start='Start',x_end='Finish',y='Phase',color='Phase',color_discrete_sequence=[TEAL,BLUE,GOLD,'#85959D']).update_layout(showlegend=False).update_yaxes(autorange='reversed'),height=250)
        st.subheader('Execution alternative: staged commissioning')
        p=D['phase']; c=st.columns(3);c[0].metric('First block',f'{p[0]:g} MW');c[1].metric('Early operation',f'{p[1]:g} months');c[2].metric('Incremental benefit',money(p[7]))
        st.caption('Before tax, financing and discounting; not incremental NPV. Requires grid, EPC, PPA and lender consent; does not establish that phasing is optimal.')
    with t[1]:
        st.subheader('Operational drivers and profitability')
        c1,c2=st.columns(2)
        with c1:chart(lines(['generation_gwh'],['Net generation'],[TEAL]),'GWh','Year')
        with c2:
            f=go.Figure();f.add_bar(x=Y.calendar_year,y=Y.ppa_revenue_usd_m,name='PPA revenue',marker_color=TEAL);f.add_bar(x=Y.calendar_year,y=Y.merchant_revenue_usd_m,name='Merchant revenue',marker_color=GOLD);f.update_layout(barmode='stack');chart(f,'USD m','Year')
        chart(lines(['total_revenue_usd_m','ebitda_usd_m','net_income_usd_m'],['Revenue','EBITDA','Net income'],[TEAL,BLUE,GOLD]),'USD m','Year')
        st.subheader('Cash generation and distributions')
        chart(lines(['project_cf_usd_m','equity_cf_usd_m','cfo_usd_m'],['Project cash flow','Equity cash flow','Operating cash flow'],[TEAL,GOLD,BLUE]),'USD m','Year')
        st.caption('Operating cash flow is not the same as changes in cash balances. Debt repayments and dividends reduce cash; reserves are maintained under the model policy. Debt ends after year 13; PPA ends after year 15.')
        chart(lines(['cash_operating_usd_m','dsra_usd_m','cash_change_usd_m'],['Operating cash','Debt service reserve','Change in cash'],[TEAL,GOLD,BLUE]),'USD m','Year')
        st.download_button('Download annual operating data',Y.to_csv(index=False),'annual_cash_flows.csv','text/csv')
    with t[2]:
        st.subheader('Funding and debt sizing')
        c1,c2=st.columns(2)
        with c1:chart(px.pie(D['funding'],names='Sources of funds',values='USD m',hole=.62,color_discrete_sequence=[TEAL,GOLD]),height=340)
        with c2:chart(px.bar(D['uses'],x='USD m',y='Uses of funds',orientation='h',color_discrete_sequence=[BLUE]).update_yaxes(autorange='reversed'),'','USD m',340)
        c=st.columns(3);c[0].metric('Cash-flow capacity',money(D['debt_capacity']));c[1].metric('65% CAPEX limit',money(D['debt_limit']));c[2].metric('Selected debt',money(M['Bank financing (debt)']))
        st.markdown('Debt is the lower of discounted conservative CFADS divided by the target DSCR and the leverage limit. Payments follow the conservative cash-flow profile; no claim of global optimization.')
        loan=Y[Y.operating_year<=A['Debt tenor']]; f=go.Figure();f.add_bar(x=loan.calendar_year,y=loan.principal_usd_m,name='Principal',marker_color=TEAL);f.add_bar(x=loan.calendar_year,y=loan.interest_usd_m,name='Interest',marker_color=GOLD);f.update_layout(barmode='stack');chart(f,'USD m','Year')
        chart(lines(['closing_debt_usd_m'],['Closing debt'],[TEAL]),'USD m','Year')
        f=go.Figure();f.add_scatter(x=loan.calendar_year,y=loan.dscr_x,name='Base-case DSCR',line=dict(color=TEAL,width=3));f.add_hline(y=A['Sizing DSCR'],line_dash='dash',line_color=RED,annotation_text='Sizing target');chart(f,'DSCR (x)','Year')
        st.write('Repayment comparison on identical conservative sizing cash flows:')
        chart(px.bar(x=['Sculpted','Equal annual payments'],y=D['debt_comparison'],color_discrete_sequence=[TEAL]).add_hline(y=A['Sizing DSCR'],line_dash='dash',line_color=RED),'Minimum sizing DSCR (x)',height=290)
    with t[3]:
        st.subheader('Scenario analysis | fixed base debt')
        chart(px.bar(S,x='scenario',y='equity_npv_usd_m',color='equity_npv_usd_m',color_continuous_scale=[[0,RED],[.5,'#C9D4D7'],[1,TEAL]],text_auto='.2f').update_layout(coloraxis_showscale=False),'Equity NPV (USD m)')
        z=S.copy(); z['equity_irr']*=100;z['project_irr']*=100
        chart(px.bar(z,x='scenario',y=['project_irr','equity_irr'],barmode='group',color_discrete_sequence=[BLUE,TEAL]).add_hline(y=A['Equity hurdle']*100,line_dash='dash',line_color=GOLD),'IRR (%)')
        st.dataframe(S.style.format({'project_irr':'{:.2%}','equity_irr':'{:.2%}','project_npv_usd_m':'{:.2f}','equity_npv_usd_m':'{:.2f}','min_dscr_x':'{:.2f}','additional_operating_equity_usd_m':'{:.2f}','incremental_pre_cod_equity_usd_m':'{:.2f}'}),hide_index=True,use_container_width=True)
        st.subheader('Budget vs. simulated actual EBITDA')
        chart(go.Figure(go.Waterfall(x=['Budget','Volume','Price','Cash cost','Simulated actual'],measure=['absolute','relative','relative','relative','total'],y=D['bridge'][:4]+[0],increasing={'marker':{'color':TEAL}},decreasing={'marker':{'color':RED}},totals={'marker':{'color':BLUE}},text=[f'{v:+.2f}' for v in D['bridge']],textposition='outside')),'USD m')
        st.caption('Downside scenario is a simulated actual, not observed performance.')
        st.subheader('Colombia risk register')
        st.markdown('ACOLGEN’s 2025 survey reported average delays of 20.5 months for projects above 20 MW and 4.1 months below 20 MW entering the system in 2024. These are historical survey results across technologies, not a forecast or proof that splitting a plant reduces delays.')
        st.dataframe(D['risks'],hide_index=True,use_container_width=True,height=420)
        st.subheader('Conditions before financial close');st.dataframe(D['conditions'],hide_index=True,use_container_width=True,height=360)
    with t[4]:
        st.subheader('Test the investment assumptions')
        st.caption('Three independent sensitivities. They do not re-run all financial statements or re-size debt. The Excel base case remains unchanged.')
        with st.container(border=True):
            st.markdown('**1 / Cost competitiveness — LCOE**')
            c=st.columns(3);cap=c[0].slider('CAPEX (USD/kWdc)',400,1000,int(A['CAPEX per kWdc']),25);cf=c[1].slider('Net capacity factor (%)',20.0,35.0,A['Net capacity factor']*100,.5);op=c[2].slider('OPEX (USD/kWac/year)',10,40,int(A['OPEX per kWac-year']),1)
            L=lcoe(D,cap,cf/100,op);st.metric('Nominal LCOE',f'${L:.2f}/MWh',f"{L-M['Cost of energy (LCOE)']:+.2f} USD/MWh",delta_color='inverse')
            caps=np.arange(400,1001,50);cfs=np.arange(20,36,1);mat=[[lcoe(D,c,f/100,op) for f in cfs] for c in caps]
            fig=go.Figure(go.Heatmap(x=cfs,y=caps,z=mat,colorscale='Tealrose',colorbar=dict(title='USD/MWh'),hovertemplate='CAPEX %{y}<br>CF %{x}%<br>LCOE $%{z:.2f}<extra></extra>'));fig.add_scatter(x=[cf],y=[cap],mode='markers',marker=dict(size=13,color=GOLD,line=dict(color='black',width=1)),name='Selected');chart(fig,'CAPEX USD/kWdc','Capacity factor (%)',420)
            st.caption('Exact proportional recalculation of workbook cost components, with discount rate, life, escalation, degradation and contingency fixed.')
        with st.container(border=True):
            st.markdown('**2 / Commercial pricing — project NPV**')
            price=st.slider('PPA price (USD/MWh)',55,125,int(A['PPA starting price']),1);n=ppa_npv(D,price);st.metric('Unlevered project NPV',money(n),money(n-B.project_npv_usd_m))
            fig=px.line(D['ppa'],x='price',y='npv',markers=True,color_discrete_sequence=[TEAL]);fig.add_scatter(x=[price],y=[n],mode='markers',marker=dict(size=12,color=GOLD),name='Selected');chart(fig,'Project NPV (USD m)','PPA price (USD/MWh)')
            st.caption('Interpolation within the workbook’s $55–125/MWh sensitivity grid; taxes and working capital are reflected in the source grid. Not an equity-return or debt-sizing simulation.')
        with st.container(border=True):
            st.markdown('**3 / Execution risk — delay after construction**')
            delay=st.slider('COD delay (months)',0.0,30.0,20.5,.5);n,extra=delay_npv(D,delay);c=st.columns(2);c[0].metric('Equity NPV',money(n),money(n-B.equity_npv_usd_m));c[1].metric('Extra sponsor funding',money(extra))
            ds=np.arange(0,30.5,.5);fig=go.Figure();fig.add_scatter(x=ds,y=[delay_npv(D,float(m))[0] for m in ds],mode='lines',line=dict(color=TEAL,width=3),name='Equity NPV');fig.add_scatter(x=[delay],y=[n],mode='markers',marker=dict(size=12,color=GOLD),name='Selected');fig.add_hline(y=0,line_dash='dash',line_color=RED);chart(fig,'Equity NPV (USD m)','Delay (months)')
            st.caption('Workbook delay logic: shift operating cash flows; sponsor pays prorated standby costs and simple interest on drawn debt at delay end. Assumes PPA and lender extensions, no penalties or termination. No probability assigned.')
        st.subheader('Base LCOE cost composition');chart(px.bar(D['costs'],x='lcoe_component',y='usd_per_mwh',color_discrete_sequence=[TEAL],text_auto='.2f'),'USD/MWh')
else:
    st.title('About the project & methodology')
    st.markdown('**Paula Montañez | Economist**\n\nIndependent portfolio project combining economic and financial analysis, energy-market context, project finance and business analytics to support investment decisions. The case is hypothetical; it is not a real developer mandate or financing approval.')
    st.subheader('Model assumptions');st.dataframe(D['assumptions'],hide_index=True,use_container_width=True,height=470)
    st.subheader('Cost of capital | CAPM cross-check');st.dataframe(D['capm'],hide_index=True,use_container_width=True)
    st.markdown('Damodaran January 2026 snapshot, global renewables beta and Colombian country risk premium. Selected screening rate is 10.5% nominal COP, separate from the indicative CAPM WACC. No FX cash flow scenarios.')
    st.subheader('Methods and limitations')
    st.markdown('Driver-based revenue; annual financial statements; CFADS-based debt sizing and sculpting; project and equity discounted cash flow; nominal and real LCOE; scenario and variance analysis. Values are cached outputs from the supplied Excel, not a live calculation engine. Valuation uses the construction/COD screening convention, without a separate development-phase cash flow schedule. Site yield, EPC and O&M quotes, tariff, permits, tax incentives and lender terms remain unverified. No monthly lender underwriting, probabilities, hedging or investment advice.')
    st.subheader('Model checks');st.dataframe(D['checks'],hide_index=True,use_container_width=True)
    st.subheader('References from the workbook')
    for label,url in D['references']:
        if url:st.markdown(f'[{label}]({url})')
    st.markdown('[Damodaran industry betas](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/Betas.html) · [Country risk premiums](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html) · [Edward Bodmer](https://edbodmer.com/solar-models/) · [SAM](https://sam.nlr.gov/financial-models.html) · [UNDP DREI](https://www.undp.org/energy/publications/drei-resources-and-tools-levelised-cost-financial-models)')
    st.caption('Reference links may update after the model snapshot. The original workbook documents input-specific sources.')
st.divider();st.caption('Independent portfolio project • Paula Montañez • Hypothetical investment screening, not a certified bank model.')
