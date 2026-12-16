"""Contento Realty - ProfitPulse AI | interactive Streamlit major project.

Launch: streamlit run app.py
First run: create administrator (no embedded default login).
"""
from datetime import date
import io
import os
import subprocess
import sys

def _running_in_streamlit() -> bool:
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        return get_script_run_ctx(suppress_warning=True) is not None
    except Exception:
        return True

if __name__ == '__main__' and not _running_in_streamlit():
    raise SystemExit(subprocess.call([
        sys.executable, '-m', 'streamlit', 'run', __file__,
        '--server.headless', 'false', *sys.argv[1:]
    ]))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import select
from src import db
from src.analytics import (
    get_data, filter_data, kpis, project_performance, monthly_cashflow,
    category_expenses, budget_variance, quality_checks, money_rupees,
)
from src.config import APP_TITLE, demo_mode_text
from src.db import IMPORT_TEMPLATES
from src.ml import forecast_revenue, expense_anomalies
from src.reports import safe_csv, make_pdf, make_zip
from src.models import users

st.set_page_config(page_title='ProfitPulse AI | Contento Realty', page_icon='🏙️',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], [data-testid="stApp"]{font-family:'DM Sans', sans-serif;}
[data-testid="stAppViewContainer"] {background:#F5F7FB;}
[data-testid="stSidebar"] {background:#101D36;}
[data-testid="stSidebar"] * {color:#ECF1FA !important;}
[data-testid="stSidebar"] .stButton button {background:#263B61;border:1px solid #536887;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {padding:3px;}
.block-container{padding-top:1.65rem;max-width:1540px;}
.brandbar{border-radius:16px;background:linear-gradient(120deg,#162443,#2246AA);padding:20px 25px;color:white;margin-bottom:16px;}
.brandbar h1{color:white;margin:0;font-size:27px;font-weight:800;}
.brandbar p{color:#DCE6FF;margin:4px 0 0;font-size:13px;}
.feature-tag{background:#EAF0FF;color:#244ED5;padding:5px 11px;border-radius:20px;font-size:12px;font-weight:700;}
[data-testid="stMetric"]{border:1px solid #E1E6F0;background:white;border-radius:13px;padding:14px 17px;box-shadow:0 4px 13px rgba(30,47,89,.035)}
[data-testid="stMetricLabel"]{font-weight:700;color:#56647E}
[data-testid="stMetricValue"]{font-weight:800;color:#182D52}
[data-testid="stForm"]{background:white;border-radius:14px;padding:18px;border:1px solid #E4E9F1;}
.small-muted{color:#61708B;font-size:13px;}
</style>''',unsafe_allow_html=True)

@st.cache_resource
def engine_resource():
    eng=db.get_engine()
    db.initialize(eng)
    return eng

eng=engine_resource()


def headline(name, subtitle=''):
    st.markdown(f'<div class="brandbar"><h1>{name}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)


def try_action(callable_func, success_text='Saved successfully'):
    try:
        callable_func()
        st.toast(success_text,icon='✅')
        st.rerun()
    except Exception as ex:
        st.error(f'Could not save: {ex}')


def df_view(frame, height=380):
    st.dataframe(frame,hide_index=True,width='stretch',height=height)


def plot(fig, height=390):
    fig.update_layout(height=height, paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',
                      font=dict(family='DM Sans, sans-serif',color='#233450'),
                      margin=dict(l=10,r=10,t=32,b=25),legend_title_text='')
    st.plotly_chart(fig,width='stretch',config={'displaylogo':False})


def money(v):
    return money_rupees(float(v))


def admin_only():
    if st.session_state.identity['role']!='admin':
        st.warning('This section requires the administrator role. Analysts have read-only access.')
        return False
    return True


def select_project(label, projects, key, value=None):
    ids = projects.id.astype(int).tolist()
    names = dict(zip(projects.id.astype(int),projects.name))
    if not ids:
        st.info('Add a project first from the Projects section.')
        return None
    default = ids.index(int(value)) if value in ids else 0
    return st.selectbox(label,ids,format_func=lambda v:names.get(v,str(v)),index=default,key=key)


def auth_ui():
    a,b,c=st.columns([1,1.5,1])
    with b:
        headline('🏙️ ProfitPulse AI', 'Advanced Business Profitability & Revenue Intelligence Platform')
        if not db.has_users(eng):
            st.info('First-time setup: create your own administrator. No default password is shipped.')
            with st.form('first_admin'):
                username=st.text_input('New administrator username',value='admin')
                password=st.text_input('Password',type='password',help='10+ characters with upper/lowercase letters and a number')
                again=st.text_input('Confirm password',type='password')
                submitted=st.form_submit_button('Create administrator',type='primary',width='stretch')
                if submitted:
                    if password!=again: st.error('Passwords do not match.')
                    else: try_action(lambda:db.create_user(username,password,first_admin=True,engine=eng),
                                     'Administrator created. Sign in now.')
        else:
            with st.form('login'):
                st.subheader('Welcome back')
                username=st.text_input('Username')
                password=st.text_input('Password',type='password')
                submitted=st.form_submit_button('Secure sign in',type='primary',width='stretch')
                if submitted:
                    user=db.authenticate(username,password,eng)
                    if user:
                        st.session_state.identity=user
                        st.rerun()
                    else: st.error('Incorrect credentials or account temporarily locked. Please retry later.')
        st.caption('Demo sample data is synthetic and for academic evaluation only.')


if 'identity' not in st.session_state:
    auth_ui()
    st.stop()

identity=st.session_state.identity
origin=db.get_origin(eng)
raw_data=get_data(eng)
p=raw_data['projects']

with st.sidebar:
    st.markdown('## 🏙️ CONTENTO REALTY')
    st.caption('PROFITPULSE AI · v2.0')
    st.markdown(f'**Signed in:** {identity["username"]}  \n**Role:** {identity["role"].title()}')
    st.divider()
    pages=['Executive Dashboard','Project Portfolio','Revenue Ledger','Expense Management',
           'Budget Intelligence','AI Revenue Forecast','Anomaly Detection','Reports & Exports',
           'Data Quality & Import','Administration','Project Guide']
    page=st.radio('WORKSPACE',pages,label_visibility='collapsed')
    st.divider()
    project_options=dict(zip(p.id.astype(int).tolist(),p.name.tolist())) if not p.empty else {}
    selected=st.multiselect('Filter projects',list(project_options),format_func=lambda v:project_options[v],
                            placeholder='All projects')
    all_dates=st.checkbox('All transaction dates',value=True)
    start_date=end_date=None
    if not all_dates:
        interval=st.date_input('Date range',value=(date(2024,1,1),date.today()),
                               min_value=date(2000,1,1),max_value=date(2100,12,31))
        if isinstance(interval,(list,tuple)) and len(interval)==2:
            start_date,end_date=interval
        else: st.info('Choose a start and end date to apply the filter.')
    st.divider()
    if st.button('Log out',width='stretch'):
        del st.session_state.identity
        st.rerun()
    st.caption('Built for academic demonstration · INR')

filtered=filter_data(raw_data,selected,start_date,end_date)
metrics=kpis(filtered)
performance=project_performance(filtered)
provenance=demo_mode_text(origin)
st.caption('⚠️ '+provenance)

if page=='Executive Dashboard':
    headline('Business Intelligence Overview', 'A unified view of receipts, costs, estimated operating surplus and collection risk')
    a,b,c,d=st.columns(4)
    a.metric('Receipts',money(metrics['received']))
    b.metric('Recorded Expenses',money(metrics['expenses']))
    c.metric('Estimated Surplus',money(metrics['estimated_surplus']))
    d.metric('Estimated Surplus Margin',f"{metrics['estimated_margin_pct']:.2f}%")
    e,f,g=st.columns(3)
    e.metric('Uncollected Agreements',money(metrics['outstanding']))
    f.metric('Projects in view',f"{metrics['projects']}")
    g.metric('Revenue records',f"{metrics['transactions']}")
    st.info('Estimated surplus = recorded receipts − expenses. It is **not** audited net profit or a substitute for accounting statements.')
    trend=monthly_cashflow(filtered)
    left,right=st.columns([1.5,1])
    with left:
        st.subheader('Revenue & Expense Trend')
        if len(trend):
            plot(px.line(trend,x='month',y=['received','expenses','surplus'],markers=True,
                     labels={'value':'INR (₹)','month':'Month','variable':'Series'},
                     color_discrete_sequence=['#2B59EA','#F5A24B','#159A82']),415)
        else: st.info('No transactions in the current filter.')
    with right:
        st.subheader('Surplus by Project')
        if not performance.empty:
            plot(px.bar(performance,x='estimated_surplus',y='name',orientation='h',
                        color='estimated_surplus',color_continuous_scale=['#75B6FF','#1F48BE'],
                        labels={'estimated_surplus':'INR (₹)','name':'Project'}),415)
    left,right=st.columns(2)
    with left:
        st.subheader('Expense Composition')
        cats=category_expenses(filtered)
        if not cats.empty: plot(px.pie(cats,values='amount',names='category',hole=.62,
                                       color_discrete_sequence=px.colors.qualitative.Set2),340)
        else: st.info('No expenses to analyze.')
    with right:
        st.subheader('Project Health')
        if not performance.empty:
            health=performance[['name','received','expenses','outstanding','estimated_surplus','margin_pct']].copy()
            df_view(health,340)
    st.subheader('Management alerts')
    over=budget_variance(filtered)
    overspent=int((over.status=='Over budget').sum()) if not over.empty else 0
    if overspent: st.warning(f'{overspent} monthly project budgets currently exceed budget.')
    if metrics['outstanding']>0: st.warning(f'{money(metrics["outstanding"])} in uncollected agreement balances (per recorded contract values).')
    if not performance.empty and (performance.margin_pct<0).any(): st.error('At least one project has a negative estimated surplus.')
    if not overspent and metrics['outstanding']<=0: st.success('No current threshold alerts from selected records.')

elif page=='Project Portfolio':
    headline('Project Portfolio','Track each property development and manage project master data')
    df_view(performance)
    if admin_only():
        st.subheader('Create project')
        with st.form('project_create',clear_on_submit=True):
            ca,cb=st.columns(2)
            name=ca.text_input('Project name')
            location=cb.text_input('City / location')
            started=ca.date_input('Start date',value=date(2024,1,1))
            status=cb.selectbox('Status',['Planning','Active','Completed','On Hold'])
            description=st.text_area('Description')
            if st.form_submit_button('Add project',type='primary'):
                try_action(lambda:db.save_project(dict(name=name,location=location,start_date=started,
                   status=status,description=description),identity['username'],eng))
        if not p.empty:
            st.subheader('Edit / remove project')
            pid=select_project('Select project',p,'project_edit_pick')
            old=p.loc[p.id==pid].iloc[0]
            with st.form('project_update'):
                ua,ub=st.columns(2)
                new_name=ua.text_input('Project name',value=old['name'])
                loc=ub.text_input('Location',value=old['location'])
                d=ua.date_input('Start date',value=old['start_date'].date())
                stat=ub.selectbox('Status',['Planning','Active','Completed','On Hold'],
                                  index=['Planning','Active','Completed','On Hold'].index(old['status']))
                desc=st.text_area('Description',value=old['description'])
                if st.form_submit_button('Save changes'):
                    try_action(lambda:db.save_project(dict(name=new_name,location=loc,start_date=d,
                          status=stat,description=desc),identity['username'],eng,record_id=pid))
            st.caption('Deleting a project with revenue or expense records is blocked by the database.')
            confirm=st.checkbox('I understand the consequences of deleting this project',key='projdelete')
            if st.button('Delete selected project',disabled=not confirm):
                try_action(lambda:db.remove_record('projects',pid,identity['username'],eng))

elif page=='Revenue Ledger':
    headline('Revenue & Collections','Agreement values, receipts and outstanding balances')
    r=filtered['revenue'].copy()
    if not r.empty:
        r['project']=r.project_id.map(project_options)
        df_view(r[['id','project','transaction_date','client','unit_ref','agreement_value','amount_received','outstanding','notes']])
    else: st.info('No revenue records. Import or add a receipt.')
    if admin_only() and not p.empty:
        tabadd,tabedit=st.tabs(['Add record','Edit / Delete record'])
        with tabadd:
            with st.form('rev_create',clear_on_submit=True):
                a,b=st.columns(2)
                pid=select_project('Project',p,'revc_project')
                date_value=a.date_input('Recorded date',date.today())
                client=b.text_input('Client / customer')
                unit=a.text_input('Unit reference')
                agreement=b.number_input('Agreement value (₹)',min_value=0.0,step=10000.0,format='%.2f')
                paid=a.number_input('Received amount (₹)',min_value=0.0,step=10000.0,format='%.2f')
                note=st.text_area('Notes')
                if st.form_submit_button('Add revenue record',type='primary'):
                    try_action(lambda:db.save_revenue(dict(project_id=pid,transaction_date=date_value,client=client,
                        unit_ref=unit,agreement_value=agreement,amount_received=paid,notes=note),identity['username'],eng))
        with tabedit:
            allr=raw_data['revenue']
            if not allr.empty:
                rid=st.selectbox('Choose record ID',allr.id.astype(int).tolist(),format_func=lambda i:
                   f'#{i} — {allr.loc[allr.id==i,"client"].iloc[0]}',key='revedit')
                rec=allr.loc[allr.id==rid].iloc[0]
                with st.form('rev_update'):
                    pid=select_project('Project',p,'revu_project',int(rec.project_id))
                    a,b=st.columns(2)
                    td=a.date_input('Recorded date',rec.transaction_date.date())
                    client=b.text_input('Client',rec.client)
                    unit=a.text_input('Unit',rec.unit_ref)
                    agr=b.number_input('Agreement value (₹)',value=float(rec.agreement_value),min_value=0.0,format='%.2f')
                    received=a.number_input('Received amount (₹)',value=float(rec.amount_received),min_value=0.0,format='%.2f')
                    notes=st.text_area('Notes',rec.notes)
                    if st.form_submit_button('Update receipt'):
                        try_action(lambda:db.save_revenue(dict(project_id=pid,transaction_date=td,client=client,
                             unit_ref=unit,agreement_value=agr,amount_received=received,notes=notes),
                             identity['username'],eng,record_id=rid))
                if st.checkbox('Confirm deletion of selected revenue record',key='rev_confirm'):
                    if st.button('Delete receipt'):
                        try_action(lambda:db.remove_record('revenue',rid,identity['username'],eng))

elif page=='Expense Management':
    headline('Expense Management','Control spending, monitor category distribution and maintain a verifiable ledger')
    e=filtered['expenses'].copy()
    if not e.empty:
        e['project']=e.project_id.map(project_options)
        df_view(e[['id','project','expense_date','category','vendor','amount','notes']])
    else: st.info('No recorded expenses in the selected period.')
    if admin_only() and not p.empty:
        add,edit=st.tabs(['Record expense','Edit / Delete expense'])
        with add:
            with st.form('exp_create',clear_on_submit=True):
                pid=select_project('Project',p,'expc_project')
                a,b=st.columns(2)
                dt=a.date_input('Expense date',date.today())
                cat=b.selectbox('Category',['Construction','Marketing','Administration','Operations','Maintenance','Legal','Other'])
                vendor=a.text_input('Vendor')
                amt=b.number_input('Amount (₹)',min_value=0.01,step=1000.0,format='%.2f')
                note=st.text_area('Notes')
                if st.form_submit_button('Save expense',type='primary'):
                    try_action(lambda:db.save_expense(dict(project_id=pid,expense_date=dt,category=cat,
                       vendor=vendor,amount=amt,notes=note),identity['username'],eng))
        with edit:
            alle=raw_data['expenses']
            if not alle.empty:
                eid=st.selectbox('Choose expense record',alle.id.astype(int).tolist(),key='expedit',
                                 format_func=lambda i:f'#{i} — ₹{alle.loc[alle.id==i,"amount"].iloc[0]:,.0f}')
                record=alle.loc[alle.id==eid].iloc[0]
                with st.form('exp_update'):
                    pid=select_project('Project',p,'expu_project',int(record.project_id))
                    a,b=st.columns(2)
                    when=a.date_input('Expense date',record.expense_date.date())
                    category=b.text_input('Category',record.category)
                    vendor=a.text_input('Vendor',record.vendor)
                    amount=b.number_input('Amount (₹)',min_value=0.01,value=float(record.amount),format='%.2f')
                    note=st.text_area('Notes',record.notes)
                    if st.form_submit_button('Update expense'):
                        try_action(lambda:db.save_expense(dict(project_id=pid,expense_date=when,category=category,
                            vendor=vendor,amount=amount,notes=note),identity['username'],eng,record_id=eid))
                if st.checkbox('Confirm deletion of selected expense',key='exp_confirm'):
                    if st.button('Delete expense'):
                        try_action(lambda:db.remove_record('expenses',eid,identity['username'],eng))

elif page=='Budget Intelligence':
    headline('Budget Intelligence','Compare recorded spending to monthly project allocation and identify overspending')
    b=budget_variance(filtered)
    a,c,d=st.columns(3)
    a.metric('Budgeted',money(float(b.budget.sum())) if not b.empty else '₹0')
    c.metric('Spend covered by budget rows',money(float(b.spent.sum())) if not b.empty else '₹0')
    d.metric('Over-budget month/project pairs',str(int((b.status=='Over budget').sum())) if not b.empty else '0')
    if not b.empty:
        b['project']=b.project_id.map(project_options)
        df_view(b[['project','month','budget','spent','variance','usage_pct','status']])
        st.caption('Budget statistics cover only project/month pairs with a defined budget; missing budget months are excluded.')
        trend=b.groupby('month',as_index=False)[['budget','spent']].sum()
        plot(px.bar(trend,x='month',y=['budget','spent'],barmode='group',
                    color_discrete_sequence=['#3563F2','#F5A34F'],labels={'value':'INR','month':'Month'}))
    if admin_only() and not p.empty:
        st.subheader('Create or update monthly budget')
        with st.form('budget_save'):
            pid=select_project('Project',p,'budget_project')
            a,bcol=st.columns(2)
            dt=a.date_input('Budget month (any day; saved as first of month)',date.today())
            amount=bcol.number_input('Monthly budget (₹)',min_value=0.0,step=1000.0,format='%.2f')
            if st.form_submit_button('Save monthly budget',type='primary'):
                try_action(lambda:db.save_budget(pid,dt,amount,identity['username'],eng))

elif page=='AI Revenue Forecast':
    headline('AI Revenue Forecast Lab','Time-ordered model comparison, honest backtesting, next-month projections and model transparency')
    col1,col2=st.columns([1,3])
    horizon=col1.slider('Months to forecast',min_value=1,max_value=12,value=6)
    col2.info('Models compete using recent held-out one-month-ahead predictions. The chosen model is fitted on available history for forward forecasts.')
    try:
        result=forecast_revenue(filtered['revenue'],horizon)
        a,b,c,d=st.columns(4)
        a.metric('Selected model',result.model_name)
        b.metric('Holdout MAE',money(result.mae))
        c.metric('Holdout RMSE',money(result.rmse))
        d.metric('Holdout MAPE',f'{result.mape:.2f}%' if result.mape is not None else 'Not defined')
        fig=go.Figure()
        history=result.history
        future=result.future
        fig.add_trace(go.Scatter(x=history.month,y=history.amount,mode='lines+markers',
                                 name='Recorded receipts',line=dict(color='#274CD2',width=3)))
        fig.add_trace(go.Scatter(x=future.month,y=future.high_estimate,mode='lines',line=dict(width=0),
                                 showlegend=False,hoverinfo='skip'))
        fig.add_trace(go.Scatter(x=future.month,y=future.low_estimate,mode='lines',
                    fill='tonexty',fillcolor='rgba(49,108,231,.13)',line=dict(width=0),
                    name='Heuristic range'))
        fig.add_trace(go.Scatter(x=future.month,y=future.forecast,mode='lines+markers',
                    name='Forward forecast',line=dict(color='#159A82',width=3,dash='dash')))
        plot(fig,475)
        st.caption(result.note)
        st.subheader('Model Comparison — Lower Error Is Better')
        df_view(result.leaderboard.round(2),height=205)
        aa,bb=st.columns(2)
        with aa:
            st.subheader('Holdout Evaluation')
            df_view(result.validation.round(2),270)
        with bb:
            st.subheader('Next Months Forecast')
            df_view(result.future.round(2),270)
        st.download_button('Download forecast CSV',safe_csv(result.future),'revenue_forecast.csv',mime='text/csv')
        if origin in ('synthetic_demo','mixed_demo_and_user'):
            st.warning('Forecast skill metrics calculated on synthetic/mixed sample records cannot demonstrate real-world prediction accuracy. Evaluate on genuine historical receipts before claiming business reliability.')
    except ValueError as err:
        st.warning(str(err))
        st.info('Import 18 or more months of historical receipts and retry. This module deliberately does not fabricate a forecast when data are insufficient.')

elif page=='Anomaly Detection':
    headline('Expense Anomaly Screening','Unsupervised Isolation Forest flags unusual expenses for manual review')
    e=filtered['expenses']
    flagged=expense_anomalies(e)
    if flagged.empty:
        st.info('At least 20 expense records are required to run the unsupervised screening model.')
    else:
        a,b,c=st.columns(3)
        a.metric('Reviewed expense records',len(flagged))
        b.metric('Flagged for review',int((flagged.flag=='Review').sum()))
        c.metric('Flagged total value',money(float(flagged.loc[flagged.flag=='Review','amount'].sum())))
        st.info('Flagged ≠ fraudulent. Isolation Forest uses transaction size and deviation from the project/category median. A human must investigate context and supporting receipts.')
        flagged['project']=flagged.project_id.map(project_options)
        sc=px.scatter(flagged,x='expense_date',y='amount',color='flag',size='amount',
                      hover_data=['id','project','category','vendor','anomaly_score'],
                      color_discrete_map={'Review':'#E05D5D','Typical':'#275BD5'},
                      labels={'amount':'Amount (₹)','expense_date':'Date'})
        plot(sc,430)
        st.subheader('Priority Review Queue')
        df_view(flagged.loc[flagged.flag=='Review',
            ['id','project','expense_date','category','vendor','amount','anomaly_score','flag']],300)
        st.download_button('Export screened expenses CSV',safe_csv(flagged),'expense_anomaly_screening.csv',mime='text/csv')

elif page=='Reports & Exports':
    headline('Download Centre','Printable management reports and structured datasets, including project filters')
    c1,c2,c3=st.columns(3)
    with c1:
        st.subheader('PDF Management Report')
        st.write('Financial summary, profitability table, budget indicators and data caveats.')
        st.download_button('Download PDF report',make_pdf(filtered,origin),
                           'Contento_Realty_Financial_Report.pdf',mime='application/pdf',width='stretch')
    with c2:
        st.subheader('Full Export Bundle')
        st.write('CSV ledgers, KPI JSON, PDF report and optional forecast outputs.')
        mlresult=None
        try: mlresult=forecast_revenue(filtered['revenue'],6)
        except ValueError: pass
        st.download_button('Download reports ZIP',make_zip(filtered,origin,mlresult),
                           'Contento_Realty_Analytics_Export.zip',mime='application/zip',width='stretch')
    with c3:
        st.subheader('Individual Data Files')
        st.write('Use source CSV downloads for Power BI refresh or independent review.')
        sel=st.selectbox('Select table',['projects','revenue','expenses','budgets'])
        st.download_button('Download '+sel+' CSV',safe_csv(filtered[sel]),
                           f'{sel}.csv',mime='text/csv',width='stretch')
    st.divider()
    st.subheader('Final academic submission checklist')
    st.markdown('''
- Capture dashboard, revenue, expense, forecast and model-evaluation screenshots.
- Replace synthetic records with real, permitted and anonymized historical data.
- Document which source data are real and which are generated.
- Train and validate models using genuine monthly receipts with chronological splits.
- Export the PDF summary and demonstrate a fresh data entry updating dashboard totals.
- Submit source code, requirements, database setup, testing report and sample output together.
''')

elif page=='Data Quality & Import':
    headline('Data Quality & Import','Validate financial consistency and ingest project, revenue, expense and budget CSV files')
    st.subheader('Quality Control Checklist')
    q=quality_checks(filtered)
    df_view(q,340)
    if not admin_only():
        st.info('CSV importing requires an administrator.')
    else:
        st.subheader('CSV Import Wizard')
        st.warning('Import records only after checking the source. Existing records are not silently deleted. Revenue/expense imports are appended; project duplicate names are rejected. Monthly budgets are updated when a project/month already exists.')
        table=st.selectbox('Import target',list(IMPORT_TEMPLATES),key='importtarget')
        headers=IMPORT_TEMPLATES[table]
        template=','.join(headers)+'\n'
        st.download_button('Download '+table+' template',template.encode('utf-8'),
                           f'{table}_template.csv',mime='text/csv')
        st.caption('Required columns: '+(', '.join(headers))+'. Dates use YYYY-MM-DD. Project names must already exist when importing revenue/expenses/budgets.')
        file=st.file_uploader('Choose UTF-8 CSV (max 5 MB)',type=['csv'],key=f'csv_{table}')
        if file:
            raw=file.getvalue()
            st.caption(f'{len(raw):,} bytes received.')
            if st.button('Validate and import CSV',type='primary'):
                try_action(lambda:db.import_csv(table,raw,identity['username'],eng),
                           'CSV imported successfully')
    st.subheader('Current Data Provenance')
    st.info(provenance)
    st.caption('Changing/adding a record to the demo dataset marks it as MIXED. A clean database can be started by pointing DATABASE_URL to a separate SQLite file or MySQL schema.')

elif page=='Administration':
    headline('Administration','Manage authenticated access, review change history and update your password')
    if admin_only():
        with eng.connect() as con:
            accounts=pd.read_sql(select(users.c.id,users.c.username,users.c.role,users.c.created_at),con)
        st.subheader('User Access Roles')
        df_view(accounts,200)
        with st.form('create_user'):
            st.subheader('Add an authorized user')
            aa,bb=st.columns(2)
            username=aa.text_input('Username')
            role=bb.selectbox('Role',['analyst','admin'])
            password=aa.text_input('New password',type='password')
            again=bb.text_input('Confirm password',type='password')
            if st.form_submit_button('Create account',type='primary'):
                if password!=again: st.error('Passwords do not match.')
                else: try_action(lambda:db.create_user(username,password,role,actor=identity['username'],engine=eng))
        st.subheader('Audit Trail')
        audit= db.load_table('audit',eng)
        if not audit.empty:
            df_view(audit.sort_values('id',ascending=False),335)
            st.download_button('Download audit log CSV',safe_csv(audit),'audit_log.csv',mime='text/csv')
    st.subheader('Change Your Password')
    with st.form('change_pass'):
        old=st.text_input('Current password',type='password')
        new=st.text_input('New password',type='password')
        again=st.text_input('Confirm new password',type='password')
        if st.form_submit_button('Update password'):
            if new!=again: st.error('New passwords do not match.')
            else: try_action(lambda:db.change_password(identity['username'],old,new,eng))

elif page=='Project Guide':
    headline('Project Documentation','Academic scope, reproducibility and scientific integrity')
    st.subheader('Title')
    st.write('**AI-Driven Business Profitability Analysis and Revenue Forecasting System**')
    st.subheader('Technology')
    st.write('Python 3.11+, Streamlit, SQLAlchemy, SQLite/MySQL, Pandas, NumPy, Plotly, Scikit-learn, ReportLab, Pytest, Power BI (legacy asset).')
    st.subheader('Core modules')
    st.write('Authentication and roles • Project master data • Agreement & receipts ledger • Expense ledger • Budget variance • AI forecast & chronological backtest • Anomaly screening • PDF/CSV/ZIP export • Data-quality checks • Audit logging.')
    st.subheader('Important limitations')
    st.warning('The original source archive contains Power BI and code/screenshots, but no raw SQL dump or transaction dataset. This package uses an explicitly synthetic replacement. Never describe the demonstration metrics as validated real-estate financial performance or use forecast accuracy from synthetic data as scientific evidence.')
    st.write('The financial metric is **estimated operating surplus**, not statutory net profit. Collected agreement balances are not independent cash reconciliation. Future forecast intervals are indicative, not calibrated prediction intervals.')
    st.subheader('How to present this in viva')
    st.write('1. Show the problem statement and relational schema. 2. Log in with your own admin credentials. 3. Explain filtered KPI cards and project profitability. 4. Add an expense and show the revised margin. 5. Explain the chronological holdout and compare ML to naive baselines. 6. Show anomaly screening and explain that alerts require human verification. 7. Export the PDF and test suite output.')
