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
page=st.sidebar.radio('Navigate',['Investment analysis','About me'])
if page=='Investment analysis':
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
    st.caption('INDEPENDENT INVESTMENT CASE  /  COLOMBIA  /  PAULA MONTAÑEZ, ECONOMIST')
    st.title('Cesar Solar PV | Project finance & investment analysis')
    st.markdown("""## The business case
As an economist, I developed this independent case to explore whether a developer could finance, build and operate a **50 MWac (66 MWdc) solar photovoltaic plant in Cesar, Colombia**, over a 25-year operating life. The analysis combines the economics of power generation with capital allocation, debt repayment and the practical constraints of developing energy infrastructure.

The proposed investment is a hypothetical greenfield project held through a special-purpose vehicle (SPV). The central question is not simply whether the solar resource is attractive, but whether the expected cash flows justify the capital committed and provide adequate debt coverage under adverse conditions.

**Questions this case addresses**
- How much investment and sponsor equity would be required, and how much debt could the project support?
- At what PPA price does the project create value, and how sensitive is that value to capital costs and generation?
- How would connection delays, cost overruns or lower energy sales affect investor returns and lender coverage?
- Could commissioning in stages create additional value compared with one commercial operation date (COD)?
""")
    st.header('1 | Why invest in solar in Colombia?')
    st.markdown('Colombia has been adding solar capacity to diversify its electricity supply. XM reports new projects entering commercial operation, including distributed generation; these figures are not a count of utility-scale plants alone.')
    c=st.columns(3);c[0].metric('2025','68 solar projects','333.87 MW added');c[1].metric('Q1 2026','55 solar projects','258.90 MW added');c[2].metric('Q3 2026','39 solar projects')
    st.caption('Source: XM annual and quarterly reports. The 2026 figures are selected quarters, not a full-year total.')
    st.markdown('[XM 2025](https://www.xm.com.co/noticias/8712-en-2025-se-declararon-en-operacion-comercial-40-proyectos-de-transmision-y-75-de) · [XM Q1 2026](https://www.xm.com.co/noticias/9003-en-el-primer-trimestre-del-2026-2-proyectos-de-transmision-y-55-de-generacion) · [XM Q3 2026](https://www.xm.com.co/noticias/9715-en-el-tercer-trimestre-del-2026-5-proyectos-de-transmision-y-42-de-generacion)')
    st.subheader('Barriers to entry: a good solar resource is not enough')
    st.markdown("""For a project of this scale, the assumed Class 1 connection route requires UPME transport-capacity allocation under the applicable rules, coordination with the network owner, and technical compliance and testing before commercial operation. Grid availability, connection works and approval milestones can determine whether the investment proceeds at all. A favorable connection study is not itself a final allocation.

Political and regulatory stability also affect long-term investment. Changes in tax law, energy-market rules or contract enforceability can alter cash flows and financing conditions. Land rights, environmental permits and meaningful prior consultation where applicable must be addressed before construction. Colombia's internal armed conflict and armed-group activity create potential site-specific security and human-rights risks, including threats to workers, access interruptions and insurance restrictions. No such exposure is assumed for a specific site in this hypothetical case. Independent legal, environmental, social and security assessments would be needed, particularly for international lenders. These risks are not assigned arbitrary probabilities.
""")
    st.markdown('[UPME: transport-capacity allocation](https://www.upme.gov.co/upme_noticias/gobierno-nacional-fortalece-la-planeacion-del-sistema-electrico-y-presenta-los-avances-del-proceso-de-asignacion-de-capacidad-de-transporte/) · [Prior consultation](https://www.mininterior.gov.co/direccion-de-autoridad-nacional-y-consulta-previa/fundamentos-de-la-consulta-previa/) · [IFC Performance Standards](https://www.ifc.org/en/insights-reports/2012/ifc-performance-standards)')
    st.header('2 | Development, financing and construction')
    st.markdown('The model assumes two years of development (2027–2028), one year of construction (2029) and commercial operation from 2030. The 12-month construction assumption is supported by Celsia’s announced 10–12 month schedule for three solar farms totaling 59.7 MW in Cesar. This is a comparable, not a national average or a guaranteed delivery time.')
    timeline=D['timeline'].groupby(['Task','Type','Owner','Gate'],sort=False,as_index=False).agg(Start=('Start','min'),Finish=('Finish','max'))
    fig=px.timeline(timeline,x_start='Start',x_end='Finish',y='Task',color='Type',color_discrete_map={'Activity':TEAL,'Milestone quarter':GOLD},hover_data=['Owner','Gate'])
    fig.update_yaxes(autorange='reversed');chart(fig,height=550)
    st.caption('Indicative schedule. Financial close and notice to proceed depend on applicable permits, connection rights, contracts and lender conditions. Milestone quarters are indicative.')
    phases=pd.DataFrame([('Operations & maintenance','2030-01-01','2055-01-01'),('PPA + merchant','2030-01-01','2045-01-01'),('Senior debt','2030-01-01','2043-01-01'),('Merchant only','2045-01-01','2055-01-01')],columns=['Phase','Start','Finish'])
    chart(px.timeline(phases,x_start='Start',x_end='Finish',y='Phase',color='Phase',color_discrete_sequence=[TEAL,BLUE,GOLD,'#85959D']).update_layout(showlegend=False).update_yaxes(autorange='reversed'),height=250)
    st.markdown('The 15-year pay-as-generated PPA covers 80% of generation, with a 13-year loan leaving a two-year contractual tail. The remaining output is sold at a modeled merchant capture price. After the PPA expires, all output is exposed to merchant pricing in the base case.')
    st.subheader('Execution strategy: one plant or phased commissioning?')
    st.markdown('ACOLGEN’s May 2025 survey reported average delays of 20.5 months for projects above 20 MW and 4.1 months for projects below 20 MW that entered the system in 2024. These are observed survey averages across technologies, not construction durations, approval deadlines or evidence that project fragmentation causes shorter delays.')
    chart(px.bar(x=['Below 20 MW','Above 20 MW'],y=[4.1,20.5],text=[4.1,20.5],color_discrete_sequence=[TEAL]).update_traces(textposition='outside'),'Average delay (months)',height=260)
    st.markdown('A single 50 MW project with one COD is retained for the base case: shared infrastructure and a simpler contract and financing structure, without assuming regulatory relief from splitting capacity. Phased commissioning is screened separately because it may accelerate cash receipts but requires approved connection arrangements, technical readiness and agreement with lenders and the offtaker.')
    p=D['phase']; c=st.columns(3);c[0].metric('First block',f'{p[0]:g} MW');c[1].metric('Early operation',f'{p[1]:g} months');c[2].metric('Incremental benefit',money(p[7]))
    st.caption('Incremental screening before tax, financing and discounting; not an incremental NPV or proof of an optimal strategy.')
    st.markdown('[Celsia construction benchmark](https://www.celsia.com/es/noticias/en-valledupar-celsia-inicia-la-construccion-de-tres-granjas-solares/) · [ACOLGEN survey, May 2025](https://acolgen.org.co/wp-content/uploads/2025/05/Informe-Encuesta-de-Tendencias-12Mayo_compressed.pdf#page=32)')
    st.header('3 | Investment economics')
    st.markdown(f"The plant requires **{money(M['Plant investment (CAPEX)'])} in physical CAPEX**, based on $600/kWdc plus 8% contingency. With a 30% net capacity factor, generation reaches {M['Year 1 generation']:.1f} GWh in year one. Annual ordinary OPEX starts at $1.00m. Including construction interest, financing fees and initial debt reserve, total funding rises to {money(M['Total funding needed'])}. These cost and resource assumptions are screening inputs, not supplier quotations or an independent yield study.")
    c=st.columns(4); c[0].metric('Physical CAPEX',money(M['Plant investment (CAPEX)'])); c[1].metric('Total funding',money(M['Total funding needed'])); c[2].metric('Year 1 generation',f"{M['Year 1 generation']:.1f} GWh");c[3].metric('Nominal LCOE',f"${M['Cost of energy (LCOE)']:.2f}/MWh")
    st.markdown('**Financial results under the modeled assumptions** — project returns measure the asset before financing; equity returns reflect the sponsor’s contribution and subsequent distributions. The model uses a selected nominal COP discount rate of 10.5% and equity hurdle of 15%, with all money displayed as USD equivalents.')
    c=st.columns(4);c[0].metric('Project NPV',money(B.project_npv_usd_m));c[1].metric('Equity NPV',money(B.equity_npv_usd_m));c[2].metric('Project IRR',pct(B.project_irr));c[3].metric('Equity IRR',pct(B.equity_irr))
    st.caption('Hypothetical results conditional on the assumptions. No actual permits, PPA or financing commitments. Development-stage cash flows are not separately modeled.')
    t=st.tabs(['Investment economics','Financial statements & cash flows','Capital & debt','FP&A and risks','Cost competitiveness'])
    with t[0]:
        st.subheader('PPA pricing | How much is a contract worth?')
        st.markdown('A long-term PPA reduces exposure to merchant prices. The initial contract price of $85/MWh is an illustrative assumption, not a verified offer. The sensitivity below isolates its effect on unlevered project value while keeping other inputs fixed.')
        price=st.slider('PPA price (USD/MWh)',55,125,int(A['PPA starting price']),1);n=ppa_npv(D,price);st.metric('Unlevered project NPV',money(n),money(n-B.project_npv_usd_m))
        fig=px.line(D['ppa'],x='price',y='npv',markers=True,color_discrete_sequence=[TEAL]);fig.add_scatter(x=[price],y=[n],mode='markers',marker=dict(size=12,color=GOLD),name='Selected');fig.add_hline(y=0,line_dash='dash',line_color=RED);chart(fig,'Project NPV (USD m)','PPA price (USD/MWh)')
        st.caption('Interpolation within the workbook’s $55–125/MWh grid; source sensitivity includes taxes and working capital. Does not resize debt or recalculate equity IRR.')
        st.subheader('Investment value across scenarios')
        z=S.copy();chart(px.bar(z,x='scenario',y=['project_npv_usd_m','equity_npv_usd_m'],barmode='group',color_discrete_sequence=[BLUE,TEAL]).update_layout(legend_title_text='Value measure').for_each_trace(lambda tr: tr.update(name={'project_npv_usd_m':'Project NPV','equity_npv_usd_m':'Equity NPV'}.get(tr.name,tr.name))),'NPV (USD m)')
        st.markdown('The difference between project and equity NPV reflects financing and different discount rates. The delay scenarios illustrate how postponed cash receipts and additional financing costs can erode shareholder value.')
        st.subheader('Cost of capital')
        st.dataframe(D['capm'],hide_index=True,use_container_width=True)
        st.caption('Damodaran January 2026 global renewable-energy inputs support an indicative CAPM cross-check; the selected project discount rate remains 10.5% nominal COP.')
    with t[1]:
        st.subheader('Operational drivers and profitability')
        c1,c2=st.columns(2)
        with c1:chart(lines(['generation_gwh'],['Net generation'],[TEAL]),'GWh','Year')
        with c2:
            f=go.Figure();f.add_bar(x=Y.calendar_year,y=Y.ppa_revenue_usd_m,name='PPA revenue',marker_color=TEAL);f.add_bar(x=Y.calendar_year,y=Y.merchant_revenue_usd_m,name='Merchant revenue',marker_color=GOLD);f.update_layout(barmode='stack');chart(f,'USD m','Year')
        chart(lines(['total_revenue_usd_m','ebitda_usd_m','net_income_usd_m'],['Revenue','EBITDA','Net income'],[TEAL,BLUE,GOLD]),'USD m','Year')
        st.subheader('Cash generation and distributions')
        st.markdown('The key financial distinction is between cash generated by the asset, cash available to lenders and cash ultimately distributed to equity. The first operating year illustrates the priority of payments.')
        row=Y.iloc[0]; reserve0=float(D['uses'].loc[D['uses']['Uses of funds']=='Initial DSRA','USD m'].iloc[0]); reserve_add=float(row.dsra_usd_m-reserve0); cash_add=float(row.cash_operating_usd_m)
        vals=[float(row.cfads_usd_m),-float(row.interest_usd_m),-float(row.principal_usd_m),-reserve_add,-cash_add,0]
        assert abs(sum(vals)-row.dividend_usd_m)<1e-6
        fig=go.Figure(go.Waterfall(x=['CFADS','Interest','Principal','DSRA top-up','Operating cash','Dividends'],measure=['absolute','relative','relative','relative','relative','total'],y=vals,text=[f'{v:+.2f}' for v in vals[:-1]]+[f'{row.dividend_usd_m:.2f}'],textposition='outside',increasing={'marker':{'color':TEAL}},decreasing={'marker':{'color':RED}},totals={'marker':{'color':BLUE}}));chart(fig,'USD m',height=380)
        st.caption('Year 1 cash flow waterfall, calculated from the workbook. CFADS is after operating costs, cash taxes and working capital. DSRA = debt service reserve account. Dividends are residual cash after debt service and reserve funding.')

        chart(lines(['project_cf_usd_m','equity_cf_usd_m','cfo_usd_m'],['Project cash flow','Equity cash flow','Operating cash flow'],[TEAL,GOLD,BLUE]),'USD m','Year')
        st.caption('Operating cash flow is not the same as changes in cash balances. Debt repayments and dividends reduce cash; reserves are maintained under the model policy. Debt ends after year 13; PPA ends after year 15.')
        chart(lines(['cash_operating_usd_m','dsra_usd_m','cash_change_usd_m'],['Operating cash','Debt service reserve','Change in cash'],[TEAL,GOLD,BLUE]),'USD m','Year')
        st.divider()
        st.subheader('Integrated financial statements | 25-year forecast')
        st.markdown('The income statement measures profitability, the balance sheet tracks the investment and its funding, and the cash flow statement explains how cash moves through the SPV. All figures are projections in USD millions equivalent, not historical accounts.')
        fs=pd.read_excel(PATH,sheet_name='Financial Statements',header=3,nrows=len(Y),engine='openpyxl')
        fs.insert(0,'Calendar year',Y.calendar_year.to_numpy())
        fs['Equity']=fs['Paid-in equity']+fs['Retained earnings']
        fs['Investing cash flow']=-fs['Replacement CAPEX']
        fs['EBITDA margin (%)']=100*fs['EBITDA']/fs['Revenue']
        fs['Net margin (%)']=100*fs['Net income']/fs['Revenue']
        st.markdown('**Income statement | From sales to net profit**')
        c1,c2=st.columns(2)
        with c1:
            chart(px.line(fs,x='Calendar year',y=['Revenue','EBITDA','EBIT','Net income'],color_discrete_sequence=[TEAL,BLUE,GOLD,'#687E88']),'USD m','Year')
        with c2:
            chart(px.line(fs,x='Calendar year',y=['EBITDA margin (%)','Net margin (%)'],color_discrete_sequence=[TEAL,GOLD]),'%','Year')
        st.caption('Depreciation reduces accounting profit but does not directly consume operating cash. Interest declines as debt is repaid. The model capitalizes inverter replacement in operating year 13; the PPA expires after year 15.')
        st.markdown('**Balance sheet | Assets and capital structure over time**')
        c1,c2=st.columns(2)
        with c1:
            chart(px.area(fs,x='Calendar year',y=['Net PP&E','NWC','Total cash (incl. DSRA)'],color_discrete_sequence=[TEAL,BLUE,GOLD]),'Assets (USD m)','Year')
        with c2:
            chart(px.bar(fs,x='Calendar year',y=['Debt','Equity'],barmode='relative',color_discrete_sequence=[BLUE,GOLD]),'Funding (USD m)','Year')
        st.caption('Net property, plant and equipment (PP&E) declines with depreciation. Debt is fully amortized after year 13. Equity includes retained earnings and reflects dividend distributions; the final year includes modeled asset retirement and cash release.')
        st.markdown('**Cash flow statement | Operating, investing and financing activities**')
        f=go.Figure()
        for col,label,color in [('CFO','Operating',TEAL),('Investing cash flow','Investing',GOLD),('Net financing flow','Financing',BLUE)]:
            f.add_bar(x=fs['Calendar year'],y=fs[col],name=label,marker_color=color)
        f.add_scatter(x=fs['Calendar year'],y=fs['Cash change'],name='Net change in cash',mode='lines+markers',line=dict(color=RED,width=2))
        f.update_layout(barmode='relative');chart(f,'USD m','Year',420)
        st.caption('Negative financing cash flow reflects debt repayments and distributions, not necessarily an operating loss. The operating-period investing flow shown here is replacement CAPEX; initial construction funding is shown separately in the investment cash flows below.')
        st.markdown('**Annual financial statements | Explore and download**')
        cols_by_statement={'Income statement':['Revenue','Cash costs','EBITDA','D&A','EBIT','Interest','Tax','Net income'], 'Balance sheet':['Total cash (incl. DSRA)','NWC','Net PP&E','Total assets','Debt','Paid-in equity','Retained earnings','Equity','Total liabilities + equity'], 'Cash flow statement':['CFO','Investing cash flow','Net financing flow','Cash change','Total cash (incl. DSRA)']}
        statement=st.selectbox('Select statement',list(cols_by_statement))
        table=fs.set_index('Calendar year')[cols_by_statement[statement]].T
        st.dataframe(table.style.format('{:,.2f}'),use_container_width=True)
        st.download_button('Download all annual financial statements (CSV)',fs.to_csv(index=False),'financial_statements.csv','text/csv')
        st.divider()
        st.subheader('Lifetime investment cash flows | From construction to year 25')
        st.markdown('Project cash flow measures the asset independently of financing; equity cash flow measures the sponsor’s initial contribution and subsequent net receipts. Including the initial investment is essential to understand capital recovery, not just operating profitability.')
        life=pd.DataFrame({'Period':['Initial investment']+[str(int(v)) for v in Y.calendar_year],'Project cash flow':[D['initial_project']]+Y.project_cf_usd_m.tolist(),'Equity cash flow':[D['initial_equity']]+Y.equity_cf_usd_m.tolist()})
        chart(px.bar(life,x='Period',y=['Project cash flow','Equity cash flow'],barmode='group',color_discrete_sequence=[TEAL,GOLD]),'USD m','Period',420)
        cumulative=life.copy();cumulative[['Project cash flow','Equity cash flow']]=life[['Project cash flow','Equity cash flow']].cumsum()
        f=px.line(cumulative,x='Period',y=['Project cash flow','Equity cash flow'],color_discrete_sequence=[TEAL,GOLD]);f.add_hline(y=0,line_dash='dash',line_color=RED);chart(f,'Cumulative cash flow (USD m)','Period',390)
        def recovery(col):
            hits=cumulative.loc[cumulative[col]>=0,'Period'];return str(hits.iloc[0]) if len(hits) else 'Not recovered'
        c=st.columns(2);c[0].metric('Project capital recovery year',recovery('Project cash flow'));c[1].metric('Equity capital recovery year',recovery('Equity cash flow'))
        st.caption('Undiscounted cumulative cash flows and first nonnegative year, not discounted payback or NPV. Initial investment uses the workbook valuation convention; separate development-stage cash flows are not modeled. No reinvestment assumption.')
        st.download_button('Download lifetime investment cash flows (CSV)',life.to_csv(index=False),'lifetime_investment_cash_flows.csv','text/csv')
        st.download_button('Download annual operating data',Y.to_csv(index=False),'annual_cash_flows.csv','text/csv')
    with t[2]:
        st.subheader('Funding and debt sizing')
        st.markdown('The funding structure combines sponsor equity and one senior loan in COP. Debt is sized by the lower of cash-flow capacity and the leverage limit. The sponsor funds the residual requirement, including financing costs and the initial reserve. The loan is modeled over 13 operating years at 11.5% nominal interest; these are hypothetical terms, not a bank commitment.')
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
        st.markdown('For FP&A, the relevant question is how much of the expected return survives execution and operating risk. A 20.5-month COD delay is modeled as a historical stress benchmark, not an expected delay or a probability forecast.')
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
        with st.expander('Conditions before financial close — lender checklist'):
            st.dataframe(D['conditions'],hide_index=True,use_container_width=True,height=360)
        with st.container(border=True):
            st.markdown('**Interactive delay sensitivity — delay after construction**')
            delay=st.slider('COD delay (months)',0.0,30.0,20.5,.5);n,extra=delay_npv(D,delay);c=st.columns(2);c[0].metric('Equity NPV',money(n),money(n-B.equity_npv_usd_m));c[1].metric('Extra sponsor funding',money(extra))
            ds=np.arange(0,30.5,.5);fig=go.Figure();fig.add_scatter(x=ds,y=[delay_npv(D,float(m))[0] for m in ds],mode='lines',line=dict(color=TEAL,width=3),name='Equity NPV');fig.add_scatter(x=[delay],y=[n],mode='markers',marker=dict(size=12,color=GOLD),name='Selected');fig.add_hline(y=0,line_dash='dash',line_color=RED);chart(fig,'Equity NPV (USD m)','Delay (months)')
            st.caption('Workbook delay logic: shift operating cash flows; sponsor pays prorated standby costs and simple interest on drawn debt at delay end. Assumes PPA and lender extensions, no penalties or termination. No probability assigned.')
    with t[4]:
        st.subheader('Cost drivers and competitiveness')
        st.caption('This sensitivity changes LCOE only; it does not re-run the financial statements or re-size debt. The Excel base case remains unchanged.')
        with st.container(border=True):
            st.markdown('**Interactive LCOE sensitivity**')
            c=st.columns(3);cap=c[0].slider('CAPEX (USD/kWdc)',400,1000,int(A['CAPEX per kWdc']),25);cf=c[1].slider('Net capacity factor (%)',20.0,35.0,A['Net capacity factor']*100,.5);op=c[2].slider('OPEX (USD/kWac/year)',10,40,int(A['OPEX per kWac-year']),1)
            L=lcoe(D,cap,cf/100,op);st.metric('Nominal LCOE',f'${L:.2f}/MWh',f"{L-M['Cost of energy (LCOE)']:+.2f} USD/MWh",delta_color='inverse')
            caps=np.arange(400,1001,50);cfs=np.arange(20,36,1);mat=[[lcoe(D,c,f/100,op) for f in cfs] for c in caps]
            fig=go.Figure(go.Heatmap(x=cfs,y=caps,z=mat,colorscale='Tealrose',colorbar=dict(title='USD/MWh'),hovertemplate='CAPEX %{y}<br>CF %{x}%<br>LCOE $%{z:.2f}<extra></extra>'));fig.add_scatter(x=[cf],y=[cap],mode='markers',marker=dict(size=13,color=GOLD,line=dict(color='black',width=1)),name='Selected');chart(fig,'CAPEX USD/kWdc','Capacity factor (%)',420)
            st.caption('Exact proportional recalculation of workbook cost components, with discount rate, life, escalation, degradation and contingency fixed.')
        st.subheader('Base LCOE cost composition');chart(px.bar(D['costs'],x='lcoe_component',y='usd_per_mwh',color_discrete_sequence=[TEAL],text_auto='.2f'),'USD/MWh')
else:
    st.title('About me')
    st.subheader('Paula Montañez | Economist')
    st.markdown("""I am a Colombian economist with experience across consulting, pricing, retail analytics and the energy sector. I combine economic and financial analysis with data analytics to understand what drives business performance and support strategic decisions.

I am naturally curious and enjoy questioning assumptions, investigating complex problems and translating data into meaningful insights. My interests include energy economics, investment evaluation, financial modeling, pricing strategy and business intelligence.

I hold a Bachelor's degree in Economics from the National University of Colombia. I have been admitted to the Master's in Applied Economics at Universidad de los Andes, starting in 2027, and I am continuing to develop my skills in machine learning and quantitative analysis.

I enjoy working at the intersection of economics, finance and data, particularly when the analysis can inform a real business or investment decision.
""")
    st.markdown('**Areas of interest:** Energy economics · Project finance · FP&A · Investment analysis · Business analytics')
    st.markdown('**Tools:** Excel · Python · SQL · Power BI · Streamlit')
if page=='Investment analysis':
    with st.expander('Model methodology, sources and limitations'):
        st.markdown('The application reads cached results from the financial workbook. Interactive sensitivities are partial analyses, not a live integrated financial model. Site yield, EPC and O&M quotes, tariff, permits and lender terms remain unverified. The valuation uses a construction/COD screening convention, without separately modeled development-stage cash flows. Monetary amounts are USD equivalents of nominal COP at an illustrative fixed conversion rate.')
        for label,url in D['references']:
            if url:st.markdown(f'[{label}]({url})')
        st.markdown('[Damodaran industry betas](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/Betas.html) · [Country risk premiums](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html) · [Edward Bodmer](https://edbodmer.com/solar-models/) · [SAM](https://sam.nlr.gov/financial-models.html) · [UNDP DREI](https://www.undp.org/energy/publications/drei-resources-and-tools-levelised-cost-financial-models)')
    st.divider();st.caption('Independent portfolio project • Paula Montañez • Hypothetical investment case, not a certified bank model.')
