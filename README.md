# Cesar Solar PV | Investment & Financial Planning
As an economist with professional experience in economic and financial analysis, consulting and the energy sector, I developed this independent project to explore the financial feasibility of investing in renewable energy infrastructure in Colombia.

The case simulates the development, construction, financing and operation of a 50 MW utility-scale solar photovoltaic plant in Cesar, Colombia, over a 25-year operating period.

My objective is to understand how technical, commercial, financial and regulatory factors interact to determine the viability of an energy investment, from both an investor's and a lender's perspective.

## Key business questions

Under what conditions is the project financially attractive?

What capital structure provides an appropriate balance between profitability and financial risk?

How do electricity prices, generation capacity and operating costs affect investment returns?

How do regulatory and construction delays impact project value?

Would phased commissioning create additional economic value?

## Financial methodology

The project integrates:

Driver-based financial planning and forecasting.

CAPEX and OPEX estimation.

Power Purchase Agreement (PPA) and merchant revenue modeling.

Integrated financial statements.

Debt sizing, debt sculpting and cash flow waterfall.

Investment valuation using NPV, IRR, WACC and LCOE.

Credit risk assessment through DSCR and LLCR.

Scenario analysis, sensitivity analysis and EBITDA variance analysis.

## The Colombian context

Beyond financial performance, the analysis considers the challenges associated with developing renewable energy projects in Colombia, including grid connection approvals, regulatory uncertainty, environmental permits, prior consultation with communities, territorial security and legal stability.

Particular attention is given to the financial implications of delays in commercial operation and their impact on shareholder returns.

## Interactive dashboard

The Streamlit application translates the financial model into an interactive decision-support tool, allowing users to explore project performance, financing structures, investment risks and the sensitivity of financial results to key assumptions.

## Tools and references

Tools: Excel, Python, Pandas, Plotly and Streamlit.

Methodological and market references: XM, UPME, ACOLGEN, IRENA, IFC, UNDP, System Advisor Model (SAM), Edward Bodmer and Aswath Damodaran (NYU Stern).

## About me

I am a Colombian economist interested in understanding the drivers of business performance, evaluating investment opportunities and translating complex financial and economic information into actionable insights.

I am particularly interested in energy economics, financial modeling, investment analysis, business analytics and strategic decision-making.

Starting in 2027, I will be pursuing a Master's in Applied Economics at Universidad de los Andes.

## Disclaimer

This is an independent analytical project based on publicly available information, industry benchmarks and illustrative assumptions. It does not represent an actual investment, financing commitment or certified bankability assessment.

Developed by Paula Montañez — Economist.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
## Deploy
Upload all files in this folder (including .streamlit/config.toml) to a new GitHub repository. In Streamlit Community Cloud select the repository, main branch and app.py. Do not upload third-party reference models or private files.

The application reads cached values from the included original workbook. The three sliders implement independent sensitivity calculations, not a complete dynamic financial model. If changing Excel assumptions, recalculate and save the workbook in Excel before replacing the file. The app uses fixed workbook cell positions; keep the structure unchanged or update model.py. Dates and context refer to this case's December 2026 snapshot. Review the workbook and source links before public release.
