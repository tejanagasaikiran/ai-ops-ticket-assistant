import sys
RULES={
 "network":(["fibre","fiber","link down","switch","bgp","ospf","packet"],"Check physical layer, optics, switch port state and recent changes."),
 "hardware":(["server","disk","memory","fan","psu"],"Check hardware health, logs and safe replacement procedure."),
 "power":(["ups","pdu","power","breaker"],"Stop and follow electrical safety procedure; escalate to facilities."),
 "safety":(["unsafe","injury","smoke","fire","hazard"],"Stop work, make area safe and escalate immediately."),
 "access":(["badge","access","permission","login"],"Verify identity and approval before granting access."),
}
def triage(text):
    low=text.lower(); category="general"; next_step="Gather impact, scope, timeline and recent changes."
    for name,(words,step) in RULES.items():
        if any(w in low for w in words): category=name; next_step=step; break
    priority="P3"
    if any(w in low for w in ["multiple","outage","down","fire","smoke","unsafe"]): priority="P1"
    elif any(w in low for w in ["degraded","intermittent","single"]): priority="P2"
    return {"category":category,"priority":priority,"next_step":next_step,
            "handover":f"{priority} {category}: {text.strip()} | Next: {next_step}"}
if __name__=="__main__":
    print(triage(" ".join(sys.argv[1:]) or "Server fan failure"))
