"""Prepare editable poster content from saved results; no estimation or raw data."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'outputs/poster_qa'
QA.mkdir(parents=True,exist_ok=True)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    def rows(name):
        with (ROOT/'outputs/empirical'/name).open(newline='') as f:return list(csv.DictReader(f))
    ci={r['term']:r for r in rows('block_bootstrap_intervals.csv') if r['model']=='Primary_10m_split_only'}
    beta=float(ci['beta_x']['estimate']);delta=float(ci['delta_interaction']['estimate'])
    lo=100*float(ci['beta_x']['block_ci_low']);hi=100*float(ci['beta_x']['block_ci_high'])
    marginal={r['participation']:r for r in rows('marginal_slopes.csv')}
    spread=float(marginal['high_Q75']['centered_share'])-float(marginal['low_Q25']['centered_share'])
    difference=100*delta*spread
    contrast=np.load(ROOT/'outputs/empirical/main_bootstrap_coefficients.npy')[:,2]*spread*100
    contrast_ci=np.quantile(contrast,[.025,.975])
    assert round(100*beta,2)==-47.12 and round(lo,2)==-82.60 and round(hi,2)==-5.46
    assert round(difference,2)==5.06 and np.round(contrast_ci,2).tolist()==[-6.62,13.94]
    content={
      '3':{'text':'Price Pressure at the Close','x':44.2,'y':50.5,'w':1160,'h':55,'size':43,'font':'Arial Black','color':'FFFFFF'},
      '4':{'text':'Do late-day price moves reverse overnight, and does the closing auction matter?','x':44.2,'y':119,'w':1130,'h':30,'size':19,'color':'D1E1EB'},
      '10':{'text':'Across 15 U.S. stocks, a 1% higher final-ten-minute return is associated with 47 bp less overnight return.\nWe cannot establish that greater closing-auction participation reduces this reversal.','x':260.6,'y':208,'w':1240,'h':54,'size':16.5,'font':'Arial Black','color':'102D43'},
      '13':{'label':'WHY THIS MATTERS','body':'Prices can move sharply just before trading ends. Do those moves last, or does some buying and selling pressure fade by the next morning?','y':352,'h':78},
      '14':{'label':'RESEARCH QUESTION','body':"Do final-ten-minute price moves reverse overnight? Is the relationship weaker when the closing auction handles more of the day’s trading?",'y':440,'h':78},
      '15':{'label':'HYPOTHESIS','body':'We expect partial reversal, and larger closing auctions to be associated with less reversal.','y':526,'h':63},
      '16':{'label':'CONTRIBUTION','body':'We test the price pattern and the possible role of the closing auction separately.','y':601,'h':63},
      '19':{'label':'STUDY SAMPLE','body':'15 equities · 37,160 eligible stock-days\n2016–2025 · SPY: separate ETF benchmark\nRiskLab: minute prices. Bloomberg: official\nclose, next open, auction and daily volumes.','x':44.2,'y':745,'w':423.5,'h':100,'size':14},
      '20':{'text':''},
      '21':{'label':'MODEL AND RESEARCH DESIGN','body':'Compare the final-ten-minute return with the official-close-to-next-open return. Test whether the relationship changes with auction share: primary-exchange auction shares / consolidated U.S. daily shares.','y':850,'h':82,'size':13.5},
      '22':{'text':'yᵢₜ = αᵢ + λᵧₘ + βxᵢₜ + γaᵢₜ + δ(xᵢₜaᵢₜ) + εᵢₜ','x':45.2,'y':941,'w':423.5,'h':36,'size':16,'font':'Cambria','color':'102D43'},
      '23':{'text':'x: final-10-minute return; y: overnight return; a: within-stock centered auction share. Stock and calendar-year-month effects; date-clustered intervals and a 20-trading-date block bootstrap.','x':44.2,'y':987,'w':423.5,'h':52,'size':12.5,'color':'4B6172'},
      '29':{'text':''},
      '30':{'text':'At stock-mean auction share, a +1% final-ten-minute move is associated with 47 bp less overnight return, holding other terms constant. The 95% interval stays below zero. This conditional change is not a full return forecast or trading profit.','x':510.1,'y':621,'w':566.6,'h':56,'size':13.2,'color':'4B6172'},
      '32':{'text':''},
      '33':{'text':'The reversal is slightly weaker at higher participation, but the difference is uncertain. Quartiles refer to within-stock centered auction share, not universal absolute percentages.','x':510.1,'y':993,'w':566.6,'h':45,'size':12.8,'color':'4B6172'},
      '36':{'label':'INTERPRETATION','body':'Part of a late-day move may be temporary. But the regression cannot tell us whether trading pressure, news or another factor caused the pattern.','y':352,'h':90},
      '37':{'label':'COMPARISON AND ROBUSTNESS','body':'The negative relationship persists with 5-, 15- and 30-minute windows and after corporate-action and early-close exclusions. Fourteen of fifteen stock estimates are negative. The auction effect is less consistent.','y':463,'h':96,'size':14},
      '38':{'label':'LIMITS OF THE EVIDENCE','body':'Only 15 selected stocks. Official closes are not all verified auction prints; next-session opens are not certified opening-auction prices. Volume adjustments and event coverage remain imperfect. These associations do not establish causality or trading profitability.','y':570,'h':106,'size':14},
      '41':{'label':'MAIN CONCLUSION','body':'Late-day price moves tend to reverse overnight in this sample. Whether larger closing auctions reduce the reversal remains unresolved.','y':739,'h':90},
      '42':{'label':'FINANCIAL OR ECONOMIC IMPLICATIONS','body':'A move just before the bell may not be a lasting price change. These results alone are not enough to design a profitable trading strategy.','y':841,'h':88},
      '43':{'label':'FUTURE RESEARCH','body':'Order-level auction data could show whether the auction absorbs temporary buying and selling pressure.\n\nDo larger closing auctions reduce reversal?','y':943,'h':95},
      '46':{'text':'Madhavan (2000). Market microstructure: A survey. Journal of Financial Markets, 3, 205–258.\nPagano & Schwartz (2003). A closing call’s impact on market quality at Euronext Paris. Journal of Financial Economics, 68, 439–484.','x':246.5,'y':1058,'w':1290,'h':30,'size':10.5,'color':'4B6172'},
      '47':{'text':'Materials: github.com/jaimecrz3/closing-auction-price-pressure  |  Observational evidence; no causal or trading-profit claim.','x':44.2,'y':1094,'w':1490,'h':16,'size':10.5,'color':'4B6172'},
    }
    chart={'beta_bp':beta*100,'beta_ci':[lo,hi],'delta':delta,
           'delta_ci':[float(ci['delta_interaction'][c]) for c in ['block_ci_low','block_ci_high']],
           'low_bp':float(marginal['low_Q25']['overnight_bp_for_plus100bp_x']),
           'high_bp':float(marginal['high_Q75']['overnight_bp_for_plus100bp_x']),
           'difference_bp':difference,'difference_ci':contrast_ci.tolist(),
           'convention':'95% percentile bootstrap, 20 scheduled trading dates, 499 draws, seed 20261121'}
    payload={'shapes':content,'chart':chart,'author':'Jaime Corzo Galdó',
      'affiliation':'University of Toronto / Master of Mathematical Finance',
      'date':'November 2026','materials':'https://github.com/jaimecrz3/closing-auction-price-pressure'}
    (QA/'poster_content.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    sources=['reports/empirical_results.md','reports/regression_tables.md','reports/final_empirical_qa.md',
             'reports/final_empirical_specification.md','outputs/empirical/block_bootstrap_intervals.csv',
             'outputs/empirical/marginal_slopes.csv','outputs/empirical/main_bootstrap_coefficients.npy',
             'presentation/final_poster/template/final_poster.pptx','presentation/final_poster/template/final_poster.pdf',
             'presentation/progress_update/Project2_Progress_Update.pptx']
    (QA/'poster_source_hashes.json').write_text(json.dumps({s:sha(ROOT/s) for s in sources},indent=2),encoding='utf-8')
    print(json.dumps(chart,indent=2))

if __name__=='__main__':main()
