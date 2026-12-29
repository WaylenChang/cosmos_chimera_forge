"""741 local validation on the uncovered fitting body."""
from motion741_body import setup,linkage,OUT,prop,K,json,np
import motion620_verify as verify
def run():
    setup()
    verify.OUT=OUT/'body'
    verify.CLIPS=(K,)
    verify.KEY=linkage.KEY
    verify.prop=prop
    balance=json.loads((OUT/'balance.json').read_bytes())
    balance["no_heel"]=prop.weigh({k:v for k,v in prop.parts().items() if k!='heel'})
    tip=prop.HEAD
    tail=prop.geometry()[0][:,1].min()
    for k in ["balanced","no_heel"]:
        x=balance[k]
        x["front_grip_to_axial_balance_mm"]=1000*(x["gravity_m"][1]-prop.RIGHT)
        x["axis_length_m"]=tip-tail
        x["front_fraction"]=(prop.RIGHT-tail)/(tip-tail)
        x["rear_fraction"]=(prop.LEFT-tail)/(tip-tail)
        x["spacing_m"]=prop.RIGHT-prop.LEFT
        print(k,x["total_kg"],x["gravity_m"],x["front_fraction"],flush=True)
    (OUT/'comparison.json').write_text(json.dumps(balance,indent=2))
    import sys
    sys.argv.append("views")
    case=verify.setup(K)
    verify.views(K,*case)
    sys.argv.pop()
    verify.audit(K,*verify.setup(K))
if __name__=="__main__":run()
