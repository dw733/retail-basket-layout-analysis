"""A five-SKU picking-layout hypothesis, selected early and checked later."""
import argparse
from collections import Counter
import hashlib
from itertools import combinations,permutations
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from reporting import write_report
BASELINE=[(1,3),(5,6),(2,9),(7,5),(9,8)]
PROPOSED=[(1,1),(1,2),(2,1),(2,2),(3,1)]

def load_lines(path):
    d=pd.read_excel(path,dtype={"InvoiceNo":str,"StockCode":str,"CustomerID":str})
    d=d.drop_duplicates();d["InvoiceDate"]=pd.to_datetime(d.InvoiceDate,errors="coerce")
    keep=d.Country.eq("United Kingdom") & d.InvoiceDate.ge("2011-01-01") & d.InvoiceDate.lt("2011-12-01")
    keep &= ~d.InvoiceNo.str.upper().str.startswith("C") & d.Quantity.gt(0) & d.UnitPrice.gt(0)
    keep &= d.StockCode.str.fullmatch(r"\d{5}[A-Za-z]?").fillna(False) & d.Description.notna()
    return d.loc[keep].copy()

def baskets(lines):
    return [set(values) for _,values in lines.groupby("InvoiceNo").StockCode]

def choose_products(early):
    counts=Counter(c for basket in early for c in basket)
    products=sorted(counts,key=lambda c:(-counts[c],c))[:30]
    co=Counter(pair for basket in early for pair in combinations(sorted(basket&set(products)),2))
    eligible=[]
    for (a,b),n in co.items():
        lift=n*len(early)/(counts[a]*counts[b])
        if n>=100 and lift>=2:eligible.append((a,b,n,lift))
    eligible.sort(key=lambda r:(-r[2],-r[3],r[0],r[1]))
    if not eligible:raise ValueError("No pair reaches the fixed discovery support/lift rules.")
    a,b,_,_=eligible[0];anchor=sorted([a,b],key=lambda c:(-counts[c],c))[0]
    links=[r for r in eligible if anchor in r[:2]][:4]
    if len(links)<4:raise ValueError("Four eligible anchor partners are required.")
    return [anchor]+[b if a==anchor else a for a,b,_,_ in links]

def pair_evidence(bags,products):
    counts=Counter(c for bag in bags for c in bag)
    result=[]
    for other in products[1:]:
        n=sum(products[0] in bag and other in bag for bag in bags)
        denominator=counts[products[0]]*counts[other]
        result.append({"other":other,"shared_baskets":n,"support_pct":n/len(bags)*100,
                       "lift":n*len(bags)/denominator if denominator else None})
    return result

def route(stops,aisle=4,bay=2):
    if not stops:return 0.0
    def distance(a,b):return abs(a[0]-b[0])*aisle+abs(a[1]-b[1])*bay
    return min(sum(distance(a,b) for a,b in zip([(0,0),*order],[*order,(0,0)])) for order in permutations(stops))

def simulate(patterns,aisle=4,bay=2,capacity=5):
    if aisle<=0 or bay<=0:raise ValueError("Distance assumptions must be positive.")
    if int(capacity)!=capacity or capacity<5:raise ValueError("The proposed five-SKU zone needs at least five whole single-product slots.")
    before=after=0.0
    for row in patterns:
        before+=route([BASELINE[i] for i in row["indices"]],aisle,bay)*row["invoices"]
        after+=route([PROPOSED[i] for i in row["indices"]],aisle,bay)*row["invoices"]
    return {"baseline_metres":before,"proposed_metres":after,
            "reduction_pct":(before-after)/before*100 if before else 0}

def run(workbook):
    path=Path(workbook);d=load_lines(path)
    early=baskets(d.loc[d.InvoiceDate.lt("2011-09-01")])
    late=baskets(d.loc[d.InvoiceDate.ge("2011-09-01")])
    products=choose_products(early)
    names=d.loc[d.InvoiceDate.lt("2011-09-01")].groupby("StockCode").Description.agg(lambda s:s.mode().iloc[0]).to_dict()
    patterns=Counter(tuple(i for i,c in enumerate(products) if c in basket) for basket in late)
    patterns=[{"indices":list(k),"invoices":v} for k,v in sorted(patterns.items()) if k]
    result={"source":{"name":"UCI Online Retail, UK positive purchase invoices, Jan–Nov 2011",
                      "url":"https://archive.ics.uci.edu/dataset/352/online-retail",
                      "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"license":"CC BY 4.0",
                      "attribution":"Chen, D. (2015). Online Retail. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33"},
            "selection_rule":"Jan–Aug discovery only: top 30 products by invoice presence, pair count >=100 and lift >=2.",
            "products":[{"code":c,"name":names[c]} for c in products],"discovery_baskets":len(early),"later_baskets":len(late),
            "discovery_pairs":pair_evidence(early,products),"confirmation_pairs":pair_evidence(late,products),
            "patterns":patterns,"baseline_positions":BASELINE,"proposed_positions":PROPOSED,
            "default_assumptions":{"aisle_spacing_m":4,"bay_spacing_m":2,"capacity_slots":5},
            "simulation":simulate(patterns),"sensitivity":[{"aisle":a,"bay":b,**simulate(patterns,a,b)} for a in (3,4,5) for b in (1.5,2,2.5)],
            "eligible_later_invoices":sum(r["invoices"] for r in patterns),
            "multi_product_later_invoices":sum(r["invoices"] for r in patterns if len(r["indices"])>=2),
            "limits":["Coordinates are an illustrative grid, not a measured warehouse layout.",
                      "Routes include only the five selected SKUs and return to the staging point; all other products are excluded.",
                      "Manhattan travel assumes unrestricted orthogonal movement; rack obstacles and cross-aisle restrictions are not modelled.",
                      "Capacity means one slot per selected SKU; real product dimensions, replenishment and safety constraints are unavailable.",
                      "Calculated distance changes are simulations. No actual picking time, labour saving or accuracy improvement was measured.",
                      "Product selection uses discovery invoices. Later invoices evaluate the fixed proposed zone."]}
    out=ROOT/"data/derived";out.mkdir(parents=True,exist_ok=True);(out/"layout_evidence.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    render(result);print(json.dumps({"products":products,"eligible_later_invoices":result["eligible_later_invoices"],"simulation":result["simulation"]},indent=2))
    return result

def render(result):
    body="""<p class="notice warning">Illustrative layout simulation. These are calculated partial routes, not measured warehouse travel, picking time or labour savings.</p>
    <section class="panel"><h2>Make the assumptions visible</h2><div class="toolbar"><label>Aisle spacing, m <input type="number" id="aisle" value="4" min="1" max="10" step=".5"></label><label>Bay spacing, m <input type="number" id="bay" value="2" min=".5" max="6" step=".5"></label><label>Available zone slots <input type="number" id="capacity" value="5" min="1" max="20"></label></div><p id="capacityNote" class="notice"></p>
    <div class="grid"><div><h3>Illustrative current layout</h3><div id="before"></div></div><div><h3>Proposed shared zone</h3><div id="after"></div></div></div></section>
    <section class="panel"><h2>Did the basket relationship persist?</h2><div id="pairs"></div><p>Each invoice contributes at most once to a product pair. Support uses the full period's invoice denominator. Lift compares the pair with independent product occurrence.</p></section>
    <section class="panel"><h2>What changes when spacing changes?</h2><p>These predeclared sensitivity cases each assume five available slots.</p><div id="sensitivity"></div></section>
    <section class="panel"><h2>Before recommending a real pilot</h2><p>Measure the actual layout, item dimensions, replenishment frequency and travel paths. Then compare a fixed pilot with the current process using observed pick time and errors. Keep the same order mix or account for the difference.</p><ul id="limits"></ul><p id="provenance" class="muted"></p></section>"""
    script="""
    function route(stops,a,b){if(!stops.length)return 0;let best=Infinity;function visit(left,previous,total){if(!left.length){best=Math.min(best,total+Math.abs(previous[0])*a+Math.abs(previous[1])*b);return;}for(let i=0;i<left.length;i++){const q=left[i],distance=Math.abs(previous[0]-q[0])*a+Math.abs(previous[1]-q[1])*b;visit(left.filter((_,j)=>i!==j),q,total+distance);}}visit(stops,[0,0],0);return best;}
    function drawing(id,points){document.getElementById(id).innerHTML='<svg viewBox="0 0 420 370" role="img" aria-label="Illustrative selected product positions"><rect x="35" y="20" width="350" height="315" fill="#eff4eb" stroke="#cddbd0"/><text x="36" y="355" font-size="12">Staging (0,0) · Grid positions are assumptions</text>'+points.map((p,i)=>'<circle cx="'+(40+p[0]*34)+'" cy="'+(30+p[1]*30)+'" r="15" fill="#16776a"/><text x="'+(40+p[0]*34)+'" y="'+(35+p[1]*30)+'" fill="white" font-size="12" text-anchor="middle">'+(i+1)+'</text>').join('')+'</svg>';}
    drawing('before',D.baseline_positions);drawing('after',D.proposed_positions);
    function update(){const a=Number(document.getElementById('aisle').value),b=Number(document.getElementById('bay').value),c=Number(document.getElementById('capacity').value);if(!(a>0&&b>0&&Number.isInteger(c)&&c>=5)){document.getElementById('capacityNote').textContent='The candidate needs five whole slots and positive distance assumptions. No result is released for the current assumptions.';cards([['Zone fit','Blocked','Adjust the assumptions']]);return;}
    let before=0,after=0;for(const row of D.patterns){before+=route(row.indices.map(i=>D.baseline_positions[i]),a,b)*row.invoices;after+=route(row.indices.map(i=>D.proposed_positions[i]),a,b)*row.invoices;}
    document.getElementById('capacityNote').textContent='Five single-product slots fit. Route includes only the selected products and a return to staging.';
    cards([['Later invoices',N(D.eligible_later_invoices,0),'Containing at least one selected SKU'],['Current partial route',N(before,0)+' m','Calculated sum across eligible invoices'],['Proposed partial route',N(after,0)+' m','Same baskets and distance assumptions'],['Simulated reduction',N((before-after)/before*100,1)+'%','No measured time-saving claim']]);}
    for(const id of ['aisle','bay','capacity'])document.getElementById(id).addEventListener('input',update);update();
    table('pairs',['Product','Discovery shared','Discovery lift','Later shared','Later lift','Later support'],D.confirmation_pairs.map((r,i)=>[D.products[i+1].code+' · '+D.products[i+1].name,D.discovery_pairs[i].shared_baskets,N(D.discovery_pairs[i].lift),r.shared_baskets,N(r.lift),N(r.support_pct)+'%']));
    table('sensitivity',['Aisle spacing','Bay spacing','Current metres','Proposed metres','Simulated reduction'],D.sensitivity.map(r=>[r.aisle+' m',r.bay+' m',N(r.baseline_metres,0),N(r.proposed_metres,0),N(r.reduction_pct,1)+'%']));
    document.getElementById('limits').innerHTML=D.limits.map(x=>'<li>'+E(x)+'</li>').join('');document.getElementById('provenance').textContent=D.selection_rule+' Source SHA-256: '+D.source.sha256;
    """
    write_report(ROOT/"layout.html","A basket pattern is the start of a picking decision.",
                 "Compare the same later invoices under visible layout and capacity assumptions.",result,body,script)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--workbook",type=Path,default=ROOT/"data/raw/Online Retail.xlsx")
    args=parser.parse_args();run(args.workbook)
