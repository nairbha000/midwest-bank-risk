import uuid
from xml.sax.saxutils import escape
def uid(): return "{"+str(uuid.uuid4()).upper()+"}"
DS={
 "top15":("federated.0bankrisktop15aa","textscan.0bankrisktop15bb","top15.csv",
   [("bank","string"),("risk_score","real"),("cash_pct","real"),("securities_pct","real"),("equity_pct","real"),("deposits_vs_2022_peak_pct","real"),("assets_mm","real")]),
 "trends":("federated.0bankrisktrendsaa","textscan.0bankrisktrendsbb","state_trends.csv",
   [("state","string"),("quarter","string"),("banks","integer"),("total_deposits_bn","real"),("median_nim_pct","real"),("median_roa_pct","real")]),
}
CAP={"bank":"Bank","risk_score":"Risk Score","cash_pct":"Cash % of Assets","securities_pct":"Securities % of Assets","equity_pct":"Equity % of Assets",
 "deposits_vs_2022_peak_pct":"Deposits vs 2022 Peak %","assets_mm":"Assets ($M)","state":"State","quarter":"Quarter","banks":"Banks",
 "total_deposits_bn":"Total Deposits ($B)","median_nim_pct":"Median Net Interest Margin %","median_roa_pct":"Median ROA %"}
def datasource(key):
    name,conn,fn,cols=DS[key]; tbl="["+fn.replace(".","#")+"]"; oid=fn+"_"+uuid.uuid4().hex.upper()
    relcols="".join(f"<column datatype='{t}' name='{c}' ordinal='{i}' />" for i,(c,t) in enumerate(cols))
    rel=f"<relation connection='{conn}' name='{fn}' table='{tbl}' type='table'><columns character-set='UTF-8' header='yes' locale='en_US' separator=','>{relcols}</columns></relation>"
    dcols="".join(f"<column caption='{escape(CAP[c])}' datatype='{t}' name='[{c}]' role='{'dimension' if t=='string' else 'measure'}' type='{'nominal' if t=='string' else 'quantitative'}' />" for c,t in cols)
    return (f"<datasource caption='{fn[:-4]}' inline='true' name='{name}' version='18.1'><connection class='federated'><named-connections>"
            f"<named-connection caption='{fn[:-4]}' name='{conn}'><connection class='textscan' directory='Data' filename='{fn}' password='' server='' /></named-connection>"
            f"</named-connections>{rel}</connection><aliases enabled='yes' />{dcols}"
            f"<column caption='{fn}' datatype='table' name='[__tableau_internal_object_id__].[{oid}]' role='measure' type='quantitative' />"
            f"<extract count='-1' enabled='true' object-id='' units='records'>"
            f"<connection access_mode='readonly' authentication='auth-none' author-locale='en_US' class='hyper' dbname='Data/Extracts/{fn[:-4]}.hyper' default-settings='hyper' schema='Extract' sslmode='' tablename='Extract' update-time='11/26/2026 11:00:00 PM' username='tableau_internal_user'>"
            f"<relation name='Extract' table='[Extract].[Extract]' type='table' /></connection></extract>"
            f"<layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />"
            f"<semantic-values><semantic-value key='[Country].[Name]' value='&quot;United States&quot;' /></semantic-values>"
            f"<object-graph><objects><object caption='{fn}' id='{oid}'><properties context=''>{rel}</properties></object></objects></object-graph></datasource>")
def ci(col,der,typ):
    tag={"nominal":"nk","quantitative":"qk","ordinal":"ok"}[typ]; d="none" if der=="None" else der.lower()
    return f"[{d}:{col}:{tag}]", f"<column-instance column='[{col}]' derivation='{der}' name='[{d}:{col}:{tag}]' pivot='key' type='{typ}' />"
def worksheet(title,key,rows,cols,mark,color=None):
    ds=DS[key][0]; insts=[]; enc=""
    def use(spec):
        n,x=ci(*spec); insts.append(x); return f"[{ds}].{n}"
    r=use(rows); c=use(cols)
    if color: enc=f"<encodings><color column='{use(color)}' /></encodings>"
    deps="".join(dict.fromkeys(insts))
    cap=next(x for x in [(CAP[k]) for k in DS[key][3] and [] ] ) if False else ""
    return (f"<worksheet name='{escape(title)}'><layout-options><title><formatted-text><run>{escape(title)}</run></formatted-text></title></layout-options><table><view><datasources><datasource caption='{DS[key][2][:-4]}' name='{ds}' /></datasources>"
            f"<datasource-dependencies datasource='{ds}'>{''.join(dcol(key,s) for s in [rows,cols]+([color] if color else []))}{deps}</datasource-dependencies>"
            f"<aggregation value='true' /></view><style /><panes><pane selection-relaxation-option='selection-relaxation-allow'><view><breakdown value='auto' /></view>"
            f"<mark class='{mark}' />{enc}</pane></panes><rows>{r}</rows><cols>{c}</cols></table><simple-id uuid='{uid()}' /></worksheet>")
def dcol(key,spec):
    col=spec[0]; t=dict(DS[key][3])[col]
    return f"<column caption='{escape(CAP[col])}' datatype='{t}' name='[{col}]' role='{'dimension' if t=='string' else 'measure'}' type='{'nominal' if t=='string' else 'quantitative'}' />"
W1="Most Exposed Banks (Risk Score)"; W2="Median Net Interest Margin by State"; W3="Total Deposits by State ($B)"; D="Midwest Bank Risk"
ws=[worksheet(W1,"top15",("bank","None","nominal"),("risk_score","Sum","quantitative"),"Bar"),
    worksheet(W2,"trends",("median_nim_pct","Sum","quantitative"),("quarter","None","nominal"),"Line",("state","None","nominal")),
    worksheet(W3,"trends",("total_deposits_bn","Sum","quantitative"),("quarter","None","nominal"),"Line",("state","None","nominal"))]
def card_win(n):
    return (f"<window class='worksheet' name='{escape(n)}'><cards><edge name='left'><strip size='160'><card type='pages' /><card type='filters' /><card type='marks' /></strip></edge>"
            f"<edge name='top'><strip size='31'><card type='columns' /></strip><strip size='31'><card type='rows' /></strip><strip size='31'><card type='title' /></strip></edge></cards><simple-id uuid='{uid()}' /></window>")
dash=(f"<dashboard name='{D}'><size maxheight='820' maxwidth='1300' minheight='820' minwidth='1300' sizing-mode='fixed' /><datasources /><zones>"
      f"<zone h='100000' id='2' type-v2='layout-basic' w='100000' x='0' y='0'>"
      f"<zone h='6000' id='3' type-v2='title' w='100000' x='0' y='0' />"
      f"<zone h='94000' id='4' name='{escape(W1)}' type-v2='visual' w='50000' x='0' y='6000' />"
      f"<zone h='47000' id='5' name='{escape(W2)}' type-v2='visual' w='50000' x='50000' y='6000' />"
      f"<zone h='47000' id='6' name='{escape(W3)}' type-v2='visual' w='50000' x='50000' y='53000' />"
      f"</zone></zones><simple-id uuid='{uid()}' /></dashboard>")
dwin=(f"<window class='dashboard' maximized='true' name='{D}'><viewpoints>"+"".join(f"<viewpoint name='{escape(n)}' />" for n in (W1,W2,W3))+f"</viewpoints><active id='-1' /><simple-id uuid='{uid()}' /></window>")
xml=("<?xml version='1.0' encoding='utf-8' ?>\n<!-- build 20262.26.0528.2205 -->\n"
 "<workbook original-version='18.1' source-build='2026.2.0 (20262.26.0528.2205)' source-platform='mac' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>"
 "<document-format-change-manifest><ObjectModelEncapsulateLegacy /><ObjectModelTableType /><SchemaViewerObjectModel /><SheetIdentifierTracking /><WindowsPersistSimpleIdentifiers /></document-format-change-manifest>"
 "<preferences /><datasources>"+datasource("top15")+datasource("trends")+"</datasources><worksheets>"+"".join(ws)+"</worksheets><dashboards>"+dash+"</dashboards>"
 "<windows>"+"".join(card_win(n) for n in (W1,W2,W3))+dwin+"</windows></workbook>")
from pathlib import Path
import csv, zipfile
from tableauhyperapi import HyperProcess, Telemetry, Connection, CreateMode, TableDefinition, TableName, SqlType, Inserter, SchemaName

HERE = Path(__file__).parent
WB = HERE / "workbook"
TYPES = {"string": SqlType.text(), "real": SqlType.double(), "integer": SqlType.big_int()}


def build_hyper(key):
    _, _, fn, cols = DS[key]
    out = WB / "Data" / "Extracts" / (fn[:-4] + ".hyper")
    out.parent.mkdir(parents=True, exist_ok=True)
    table = TableDefinition(TableName("Extract", "Extract"), [TableDefinition.Column(c, TYPES[t]) for c, t in cols])
    conv = {"string": str, "real": float, "integer": int}
    with open(WB / "Data" / fn, newline="") as f:
        rows = [[conv[t](r[c]) for c, t in cols] for r in csv.DictReader(f)]
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hp:
        with Connection(hp.endpoint, str(out), CreateMode.CREATE_AND_REPLACE) as con:
            con.catalog.create_schema(SchemaName("Extract"))
            con.catalog.create_table(table)
            with Inserter(con, table) as ins:
                ins.add_rows(rows); ins.execute()
    return len(rows)


for k in DS:
    print(k, build_hyper(k), "rows")
(WB / "Midwest_Bank_Risk.twb").write_text(xml)
with zipfile.ZipFile(HERE / "Midwest_Bank_Risk.twbx", "w", zipfile.ZIP_DEFLATED) as z:
    z.write(WB / "Midwest_Bank_Risk.twb", "Midwest_Bank_Risk.twb")
    for f in sorted((WB / "Data").rglob("*")):
        if f.is_file():
            z.write(f, str(f.relative_to(WB)))
print("wrote", HERE / "Midwest_Bank_Risk.twbx")
