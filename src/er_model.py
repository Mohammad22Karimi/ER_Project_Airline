"""
EER model of the integrated Airline & Airport system (Elmasri/Navathe notation)
and a Graphviz generator for the full diagram and the three sub-environment views.

Notation used in the output:
  rectangle            = strong entity       double rectangle  = weak entity
  diamond              = relationship        double diamond    = identifying relationship
  oval, underlined     = key attribute       oval, dashed-underline = partial key (weak entity)
  double oval          = multivalued attr    dashed oval       = derived attribute
  oval with sub-ovals  = composite attribute
  single line          = partial participation
  double line          = total participation
  1 / N / M on lines   = cardinality ratio
  circle "d" / "o"     = disjoint / overlapping specialization (⊂ on subclass line)
  circle "U"           = category (union type)
"""
import subprocess, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# ---------------------------------------------------------------- model ----
# groups: F = flight ops & fleet, H = human resources, S = sales
ENT = {}   # name -> dict(weak, attrs, groups)
REL = []   # dict(name, ident, ends=[(entity, card, total)], attrs, groups)
ISA = []   # dict(sup, kind, total, subs, groups)
CAT = []   # dict(cat, sups, total, groups)
SHARED = []  # (subclass, [superclasses])

def E(name, attrs, groups="", weak=False, ctx=False):
    ENT[name] = dict(weak=weak, attrs=attrs, groups=set(groups), ctx=ctx)

def R(name, ends, groups="", attrs=(), ident=False):
    REL.append(dict(name=name, ends=ends, attrs=list(attrs), groups=set(groups), ident=ident))

K = lambda n: (n, "key")
PK = lambda n: (n, "pkey")
MV = lambda n: (n, "mv")
DV = lambda n: (n, "der")
A = lambda n: (n, "plain")
COMP = lambda n, parts, mv=False: (n, "comp_mv" if mv else "comp", parts)

# ---- (A) fleet & maintenance
E("AIRCRAFT", [K("RegNo"), A("Manufacturer"), A("Model"), A("BuildYear"),
               A("PassengerCapacity"), A("CargoCapacity")], "FS")
E("ENGINE", [K("SerialNo"), A("Power"), A("OperatingHours")], "F")
E("ENGINE_INSTALLATION", [PK("InstallDate"), A("RemovalDate")], "F", weak=True)
R("INSTALL_OF", [("ENGINE", "1", False), ("ENGINE_INSTALLATION", "N", True)], "F", ident=True)
R("MOUNTED_ON", [("ENGINE_INSTALLATION", "N", True), ("AIRCRAFT", "1", True)], "F")
E("CABIN", [PK("CabinNo"), A("CabinClass")], "F", weak=True)
R("HAS_CABIN", [("AIRCRAFT", "1", True), ("CABIN", "N", True)], "F", ident=True)
E("SEAT", [PK("SeatNo"), A("Class"), A("Position")], "FS", weak=True)
R("HAS_SEAT", [("AIRCRAFT", "1", True), ("SEAT", "N", True)], "FS", ident=True)
E("REPAIR", [PK("RepairDate"), PK("RepairType"), A("Description"), A("Cost"), A("Duration")], "F", weak=True)
R("REPAIRED", [("AIRCRAFT", "1", False), ("REPAIR", "N", True)], "F", ident=True)
E("TECH_SERVICE", [PK("ServiceDate"), PK("ServiceType")], "FH", weak=True)
R("SERVICED", [("AIRCRAFT", "1", False), ("TECH_SERVICE", "N", True)], "F", ident=True)
R("PERFORMED_BY", [("TECH_SERVICE", "N", True), ("TECHNICIAN", "1", False)], "FH")
R("SERVICED_IN", [("TECH_SERVICE", "N", True), ("HANGAR", "1", False)], "F")

# ---- (B) ownership
E("PERSON", [K("PersonCode")], "F")
E("COMPANY", [K("CompanyRegCode")], "F")
E("BANK", [K("BankCode")], "F")
E("OWNER", [K("OwnerID")], "F")
CAT.append(dict(cat="OWNER", sups=["PERSON", "COMPANY", "BANK"], total=False, groups=set("F")))
E("OWNERSHIP", [PK("StartDate"), A("EndDate"), A("Percentage")], "F", weak=True)
R("OWNED", [("AIRCRAFT", "1", True), ("OWNERSHIP", "N", True)], "F", ident=True)
R("HOLDS", [("OWNER", "1", True), ("OWNERSHIP", "N", True)], "F", ident=True)

# ---- (C) airports, schedule, execution
E("AIRPORT", [K("ICAO_Code"), K("IATA_Code"), A("Name"), A("City"), A("Country"),
              A("RunwayCount"), MV("Phone")], "FS")
E("GATE", [PK("GateNo"), A("Terminal"), A("Status")], "F", weak=True)
R("HAS_GATE", [("AIRPORT", "1", False), ("GATE", "N", True)], "F", ident=True)
E("HANGAR", [PK("HangarNo")], "F", weak=True)
R("HAS_HANGAR", [("AIRPORT", "1", False), ("HANGAR", "N", True)], "F", ident=True)
E("FLIGHT", [K("FlightNo"), A("SchedDepTime"), A("SchedArrTime"), MV("WeekDay")], "FS")
R("ORIGIN", [("FLIGHT", "N", True), ("AIRPORT", "1", False)], "FS")
R("DESTINATION", [("FLIGHT", "N", True), ("AIRPORT", "1", False)], "FS")
E("FLIGHT_INSTANCE", [PK("FlightDate"), A("Delay"), A("Status")], "FHS", weak=True)
R("INSTANCE_OF", [("FLIGHT", "1", False), ("FLIGHT_INSTANCE", "N", True)], "FS", ident=True)
R("OPERATED_BY", [("FLIGHT_INSTANCE", "N", True), ("AIRCRAFT", "1", False)], "FS")
R("AT_GATE", [("FLIGHT_INSTANCE", "N", False), ("GATE", "1", False)], "F")
R("STOPOVER", [("FLIGHT_INSTANCE", "M", False), ("AIRPORT", "N", False)], "F",
  attrs=[A("ArrivalTime"), A("DepartureTime")])

# ---- (D) employees
E("EMPLOYEE", [K("PersonnelNo"), K("NationalID"), COMP("Name", ["FName", "LName"]),
               A("BirthDate"), DV("Age"), A("Address"), MV("Phone"), A("HireDate"), A("Salary")], "H")
E("FLIGHT_EMPLOYEE", [], "HF")
E("GROUND_EMPLOYEE", [], "H")
ISA.append(dict(sup="EMPLOYEE", kind="d", total=True, subs=["FLIGHT_EMPLOYEE", "GROUND_EMPLOYEE"], groups=set("H")))
E("PILOT", [A("LicenseNo"), A("TotalFlightHours"), A("Rank")], "HF")
E("FLIGHT_ATTENDANT", [COMP("Language", ["LangName", "Level"], mv=True)], "H")
E("FLIGHT_ENGINEER", [MV("AuthorizedModel")], "H")
ISA.append(dict(sup="FLIGHT_EMPLOYEE", kind="d", total=True,
                subs=["PILOT", "FLIGHT_ATTENDANT", "FLIGHT_ENGINEER"], groups=set("H")))
E("ADMIN_STAFF", [], "H")
E("TECHNICIAN", [], "HF")
E("SALES_STAFF", [], "H")
ISA.append(dict(sup="GROUND_EMPLOYEE", kind="d", total=True,
                subs=["ADMIN_STAFF", "TECHNICIAN", "SALES_STAFF"], groups=set("H")))
E("INSTRUCTOR", [A("TrainingField")], "H")
E("SAFETY_INSPECTOR", [A("InspectionLicenseNo")], "HF")
ISA.append(dict(sup="EMPLOYEE", kind="o", total=False,
                subs=["INSTRUCTOR", "SAFETY_INSPECTOR"], groups=set("H")))
E("PILOT_INSTRUCTOR", [A("TeachingHours")], "H")
SHARED.append(("PILOT_INSTRUCTOR", ["PILOT", "INSTRUCTOR"]))
E("CERTIFICATE", [PK("CertType"), PK("IssueDate"), A("ExpiryDate"), A("IssuingAuthority")], "H", weak=True)
R("HAS_CERT", [("FLIGHT_EMPLOYEE", "1", False), ("CERTIFICATE", "N", True)], "H", ident=True)

# ---- (E) crew, training, safety evaluation
E("CREW_ASSIGNMENT", [A("CrewRole"), A("DutyHours")], "FH", weak=True)
R("CREW_OF", [("FLIGHT_INSTANCE", "1", True), ("CREW_ASSIGNMENT", "N", True)], "FH", ident=True)
R("SERVES_AS", [("FLIGHT_EMPLOYEE", "1", False), ("CREW_ASSIGNMENT", "N", True)], "FH", ident=True)
R("EVALUATES", [("SAFETY_INSPECTOR", "1", False), ("CREW_ASSIGNMENT", "N", False)], "FH",
  attrs=[A("Score"), A("Comment"), A("EvalDate")])
E("TRAINING_COURSE", [K("CourseCode"), A("StartDate"), A("Duration")], "H")
R("TEACHES", [("INSTRUCTOR", "1", False), ("TRAINING_COURSE", "N", True)], "H")
R("ATTENDS", [("FLIGHT_EMPLOYEE", "M", False), ("TRAINING_COURSE", "N", True)], "H")

# ---- (F) passengers, buyers, reservation, ticket, baggage
E("PASSENGER", [K("PassengerCode"), A("PassportNo"), COMP("Name", ["FName", "LName"]),
                A("Nationality"), A("BirthDate")], "S")
E("CORPORATE", [K("CorpCode")], "S")
E("AGENCY", [K("AgencyCode")], "S")
E("BUYER", [K("BuyerID")], "S")
CAT.append(dict(cat="BUYER", sups=["PASSENGER", "CORPORATE", "AGENCY"], total=False, groups=set("S")))
E("TICKET", [PK("TicketNo"), A("Class"), A("Price"), A("IssueDate")], "S", weak=True)
R("TICKET_FOR", [("PASSENGER", "1", False), ("TICKET", "N", True)], "S", ident=True)
R("ISSUED_ON", [("FLIGHT_INSTANCE", "1", False), ("TICKET", "N", True)], "S", ident=True)
R("SEATED_IN", [("TICKET", "N", True), ("SEAT", "1", False)], "S")
R("PURCHASED_BY", [("TICKET", "N", True), ("BUYER", "1", True)], "S")
E("RESERVATION", [K("ReservationNo"), A("TravelDate"), A("ResStatus")], "S")
R("RESERVES", [("RESERVATION", "N", True), ("PASSENGER", "1", False)], "S")
R("RESERVED_FLIGHT", [("RESERVATION", "N", True), ("FLIGHT", "1", False)], "S")
R("CONVERTED_TO", [("RESERVATION", "1", False), ("TICKET", "1", False)], "S")
E("BAGGAGE", [K("TagNo"), A("Weight")], "S")
R("CHECKED_ON", [("TICKET", "1", False), ("BAGGAGE", "N", True)], "S")
E("LOST_BAGGAGE", [A("ReportDate")], "S")
ISA.append(dict(sup="BAGGAGE", kind=None, total=False, subs=["LOST_BAGGAGE"], groups=set("S")))
E("TRACKING_RECORD", [PK("TrackTime"), A("Location"), A("TrackStatus"), A("Note")], "S", weak=True)
R("TRACKED_BY", [("LOST_BAGGAGE", "1", True), ("TRACKING_RECORD", "N", True)], "S", ident=True)

# ------------------------------------------------------------- render ------
FONT = "Helvetica"
TOTAL = 'color="black:invis:black",penwidth=1.2'

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def attr_nodes(owner, attrs, lines, prefix):
    for i, a in enumerate(attrs):
        name, kind = a[0], a[1]
        nid = f"{prefix}_{owner}_{i}"
        if kind == "key":
            lines.append(f'{nid} [shape=ellipse,label=<<U>{esc(name)}</U>>];')
        elif kind == "pkey":
            lines.append(f'{nid} [shape=ellipse,margin=0.02,label=<<TABLE BORDER="0" CELLBORDER="1" CELLPADDING="0" CELLSPACING="0">'
                         f'<TR><TD SIDES="B" STYLE="dashed">{esc(name)}</TD></TR></TABLE>>];')
        elif kind == "mv":
            lines.append(f'{nid} [shape=ellipse,peripheries=2,label="{name}"];')
        elif kind == "der":
            lines.append(f'{nid} [shape=ellipse,style=dashed,label="{name}"];')
        elif kind in ("comp", "comp_mv"):
            per = 2 if kind == "comp_mv" else 1
            lines.append(f'{nid} [shape=ellipse,peripheries={per},label="{name}"];')
            for j, p in enumerate(a[2]):
                lines.append(f'{nid}_{j} [shape=ellipse,label="{p}"];')
                lines.append(f'{nid} -- {nid}_{j};')
        else:
            lines.append(f'{nid} [shape=ellipse,label="{name}"];')
        lines.append(f'{owner} -- {nid} [len=1.1];')

def build(group=None, title="", engine="neato", notes=()):
    inc = lambda g: group is None or group in g
    ents = {n for n, e in ENT.items() if inc(e["groups"])}
    rels = [r for r in REL if inc(r["groups"])]
    for r in rels:
        ents |= {e for e, _, _ in r["ends"]}
    isas = [s for s in ISA if inc(s["groups"])]
    for s in isas:
        ents |= {s["sup"], *s["subs"]}
    cats = [c for c in CAT if inc(c["groups"])]
    for c in cats:
        ents |= {c["cat"], *c["sups"]}
    shared = [s for s in SHARED if inc(ENT[s[0]]["groups"])]
    for s, sups in shared:
        ents |= {s, *sups}
    # entities that only appear as context (not in this group) are drawn grey w/o attributes
    L = [f'graph ER {{',
         f'layout={engine}; overlap=prism; overlap_scaling=-6; sep="+14"; splines=true; outputorder=edgesfirst;',
         f'label=<<B>{esc(title)}</B>>; labelloc=t; fontsize=28; fontname="{FONT}"; pad=0.4; bgcolor=white;',
         f'node [fontname="{FONT}", fontsize=11, style=filled, fillcolor=white];',
         f'edge [fontname="{FONT}", fontsize=12, len=1.6];']
    for n in sorted(ents):
        e = ENT[n]
        home = inc(e["groups"]) and not e.get("ctx")
        fill = "#dbe9ff" if home else "#eeeeee"
        per = 2 if e["weak"] else 1
        L.append(f'{n} [shape=box,peripheries={per},fillcolor="{fill}",fontsize=13,label=<<B>{n}</B>>];')
        if home:
            attr_nodes(n, e["attrs"], L, "a")
    for k, r in enumerate(rels):
        rid = f"R_{r['name']}"
        per = 2 if r["ident"] else 1
        L.append(f'{rid} [shape=diamond,peripheries={per},fillcolor="#fff2cc",label="{r["name"]}",fontsize=10];')
        for ent, card, total in r["ends"]:
            st = TOTAL if total else 'color=black'
            L.append(f'{ent} -- {rid} [label="{card}",fontcolor="#c00000",{st}];')
        attr_nodes(rid, r["attrs"], L, "ra")
    for k, s in enumerate(isas):
        sup, subs = s["sup"], s["subs"]
        st = TOTAL if s["total"] else 'color=black'
        if s["kind"] is None:
            for sb in subs:
                L.append(f'{sup} -- {sb} [label="⊂",fontsize=16,len=1.4];')
            continue
        cid = f"ISA_{sup}_{k}"
        L.append(f'{cid} [shape=circle,width=0.35,fixedsize=true,fillcolor="#e2f0d9",label="{s["kind"]}",fontsize=14];')
        L.append(f'{sup} -- {cid} [{st},len=1.0];')
        for sb in subs:
            L.append(f'{cid} -- {sb} [label="⊂",fontsize=16,len=1.3];')
    for k, c in enumerate(cats):
        cid = f"CAT_{c['cat']}"
        L.append(f'{cid} [shape=circle,width=0.35,fixedsize=true,fillcolor="#e2f0d9",label="U",fontsize=14];')
        for sp in c["sups"]:
            L.append(f'{sp} -- {cid} [len=1.3];')
        st = TOTAL if c["total"] else 'color=black'
        L.append(f'{cid} -- {c["cat"]} [label="⊂",fontsize=16,{st},len=1.0];')
    for s, sups in shared:
        for sp in sups:
            L.append(f'{sp} -- {s} [label="⊂",fontsize=16,len=1.6];')
    if notes:
        txt = "".join(f'<TR><TD ALIGN="LEFT">{esc(n)}</TD></TR>' for n in notes)
        L.append(f'NOTES [shape=note,fillcolor="#fffbe6",fontsize=12,label=<<TABLE BORDER="0"><TR><TD ALIGN="LEFT"><B>Notes / constraints of this view</B></TD></TR>{txt}</TABLE>>];')
    L.append("}")
    return "\n".join(L)

def snapshot():
    return dict(ENT=dict(ENT), REL=list(REL), ISA=list(ISA), CAT=list(CAT), SHARED=list(SHARED))

def reset():
    ENT.clear(); REL.clear(); ISA.clear(); CAT.clear(); SHARED.clear()

def render(fname, title, notes=()):
    dot = build(None, title, notes=notes)
    p = os.path.join(OUT, fname + ".dot")
    open(p, "w").write(dot)
    for fmt in ("svg", "png", "pdf"):
        extra = ["-Gdpi=110"] if fmt == "png" else []
        subprocess.run(["dot", "-Kneato", f"-T{fmt}", *extra, p, "-o", os.path.join(OUT, f"{fname}.{fmt}")], check=True)
    print("ok", fname)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    render("airline_EER_full", "Integrated EER Diagram - Airline & Airport System (after view integration)")
    sys.modules["er_model"] = sys.modules["__main__"]
    import er_views
    for fname, title, define, notes in er_views.VIEWS:
        reset(); define()
        render(fname, title, notes)
