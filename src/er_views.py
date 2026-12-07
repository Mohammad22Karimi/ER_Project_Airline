"""
Pre-integration views (one per sub-environment), drawn exactly as each group of
users described its part of the system, with that group's own vocabulary.
These are integrated afterwards into the single model in er_model.py.
Grey entities belong to another sub-environment and are shown only as anchors.
"""
from er_model import E, R, K, PK, MV, DV, A, COMP, ISA, CAT, SHARED


def ops_view():
    # --- fleet & components
    E("AIRCRAFT", [K("RegNo"), A("Manufacturer"), A("Model"), A("BuildYear"),
                   A("PassengerCapacity"), A("CargoCapacity")])
    E("ENGINE", [K("SerialNo"), A("Power"), A("OperatingHours")])
    E("ENGINE_INSTALLATION", [PK("InstallDate"), A("RemovalDate")], weak=True)
    R("INSTALL_OF", [("ENGINE", "1", False), ("ENGINE_INSTALLATION", "N", True)], ident=True)
    R("MOUNTED_ON", [("ENGINE_INSTALLATION", "N", True), ("AIRCRAFT", "1", True)])
    E("CABIN", [PK("CabinNo"), A("CabinClass")], weak=True)
    R("HAS_CABIN", [("AIRCRAFT", "1", True), ("CABIN", "N", True)], ident=True)
    E("SEAT", [PK("SeatNo"), A("Class"), A("Position")], weak=True)
    R("HAS_SEAT", [("AIRCRAFT", "1", True), ("SEAT", "N", True)], ident=True)
    # --- maintenance
    E("REPAIR", [PK("RepairDate"), PK("RepairType"), A("Description"), A("Cost"), A("Duration")], weak=True)
    R("REPAIRED", [("AIRCRAFT", "1", False), ("REPAIR", "N", True)], ident=True)
    E("TECHNICIAN", [K("PersonnelNo")], ctx=True)
    E("TECH_SERVICE", [PK("ServiceDate"), PK("ServiceType")], weak=True)
    R("SERVICED", [("AIRCRAFT", "1", False), ("TECH_SERVICE", "N", True)], ident=True)
    R("PERFORMED_BY", [("TECH_SERVICE", "N", True), ("TECHNICIAN", "1", False)])
    E("HANGAR", [PK("HangarNo")], weak=True)
    R("SERVICED_IN", [("TECH_SERVICE", "N", True), ("HANGAR", "1", False)])
    # --- ownership
    E("PERSON", [K("PersonCode")]); E("COMPANY", [K("CompanyRegCode")]); E("BANK", [K("BankCode")])
    E("OWNER", [K("OwnerID")])
    CAT.append(dict(cat="OWNER", sups=["PERSON", "COMPANY", "BANK"], total=False, groups=set()))
    E("OWNERSHIP", [PK("StartDate"), A("EndDate"), A("Percentage")], weak=True)
    R("OWNED", [("AIRCRAFT", "1", True), ("OWNERSHIP", "N", True)], ident=True)
    R("HOLDS", [("OWNER", "1", True), ("OWNERSHIP", "N", True)], ident=True)
    # --- airports (operations records the 4-letter ICAO code)
    E("AIRPORT", [K("ICAO_Code"), A("Name"), A("City"), A("Country"), A("RunwayCount"), MV("Phone")])
    R("HAS_HANGAR", [("AIRPORT", "1", False), ("HANGAR", "N", True)], ident=True)
    # --- schedule & flights (in operations, "FLIGHT" = one execution on a date)
    E("FLIGHT_PROGRAM", [K("FlightNo"), A("SchedDepTime"), A("SchedArrTime"), MV("WeekDay")])
    R("ORIGIN", [("FLIGHT_PROGRAM", "N", True), ("AIRPORT", "1", False)])
    R("DESTINATION", [("FLIGHT_PROGRAM", "N", True), ("AIRPORT", "1", False)])
    E("FLIGHT", [PK("FlightDate"), A("Delay"), A("Status"), A("GateNo")], weak=True)
    R("RUN_OF", [("FLIGHT_PROGRAM", "1", False), ("FLIGHT", "N", True)], ident=True)
    R("OPERATED_BY", [("FLIGHT", "N", True), ("AIRCRAFT", "1", False)])
    R("STOPOVER", [("FLIGHT", "M", False), ("AIRPORT", "N", False)],
      attrs=[A("ArrivalTime"), A("DepartureTime")])
    # --- crew (operations calls flight staff "CREW") and occupants
    E("CREW", [K("PersonnelNo"), A("Name")])
    R("ON_DUTY", [("CREW", "M", False), ("FLIGHT", "N", True)], attrs=[A("CrewRole"), A("DutyHours")])
    E("OCCUPANT", [K("PassengerCode"), A("Name")], ctx=True)
    R("ON_BOARD", [("OCCUPANT", "M", False), ("FLIGHT", "N", False)])


def hr_view():
    E("EMPLOYEE", [K("PersonnelNo"), K("NationalID"), COMP("Name", ["FName", "LName"]),
                   A("BirthDate"), DV("Age"), A("Address"), MV("Phone"), A("HireDate"), A("Salary")])
    E("FLIGHT_EMPLOYEE", []); E("GROUND_EMPLOYEE", [])
    ISA.append(dict(sup="EMPLOYEE", kind="d", total=True, subs=["FLIGHT_EMPLOYEE", "GROUND_EMPLOYEE"], groups=set()))
    E("PILOT", [A("LicenseNo"), A("TotalFlightHours"), A("Rank")])
    E("FLIGHT_ATTENDANT", [COMP("Language", ["LangName", "Level"], mv=True)])
    E("FLIGHT_ENGINEER", [MV("AuthorizedModel")])
    ISA.append(dict(sup="FLIGHT_EMPLOYEE", kind="d", total=True,
                    subs=["PILOT", "FLIGHT_ATTENDANT", "FLIGHT_ENGINEER"], groups=set()))
    E("ADMIN_STAFF", []); E("TECHNICIAN", []); E("SALES_STAFF", [])
    ISA.append(dict(sup="GROUND_EMPLOYEE", kind="d", total=True,
                    subs=["ADMIN_STAFF", "TECHNICIAN", "SALES_STAFF"], groups=set()))
    E("INSTRUCTOR", [A("TrainingField")]); E("SAFETY_INSPECTOR", [A("InspectionLicenseNo")])
    ISA.append(dict(sup="EMPLOYEE", kind="o", total=False, subs=["INSTRUCTOR", "SAFETY_INSPECTOR"], groups=set()))
    E("PILOT_INSTRUCTOR", [A("TeachingHours")])
    SHARED.append(("PILOT_INSTRUCTOR", ["PILOT", "INSTRUCTOR"]))
    E("CERTIFICATE", [PK("CertType"), PK("IssueDate"), A("ExpiryDate"), A("IssuingAuthority")], weak=True)
    R("HAS_CERT", [("FLIGHT_EMPLOYEE", "1", False), ("CERTIFICATE", "N", True)], ident=True)
    E("TRAINING_COURSE", [K("CourseCode"), A("StartDate"), A("Duration")])
    R("TEACHES", [("INSTRUCTOR", "1", False), ("TRAINING_COURSE", "N", True)])
    R("ATTENDS", [("FLIGHT_EMPLOYEE", "M", False), ("TRAINING_COURSE", "N", True)])
    # safety evaluation is about one employee's presence on one flight run
    E("FLIGHT_RUN", [K("FlightNo+Date")], ctx=True)
    E("PRESENCE", [A("Role"), A("PresenceHours")], weak=True)
    R("PRESENT_ON", [("FLIGHT_RUN", "1", True), ("PRESENCE", "N", True)], ident=True)
    R("PRESENT_AS", [("FLIGHT_EMPLOYEE", "1", False), ("PRESENCE", "N", True)], ident=True)
    R("EVALUATES", [("SAFETY_INSPECTOR", "1", False), ("PRESENCE", "N", False)],
      attrs=[A("Score"), A("Comment"), A("EvalDate")])


def sales_view():
    E("PASSENGER", [K("PassengerCode"), A("PassportNo"), COMP("Name", ["FName", "LName"]),
                    A("Nationality"), A("BirthDate")])
    E("CORPORATE", [K("CorpCode")]); E("AGENCY", [K("AgencyCode")])
    E("BUYER", [K("BuyerID")])
    CAT.append(dict(cat="BUYER", sups=["PASSENGER", "CORPORATE", "AGENCY"], total=False, groups=set()))
    # sales records the 3-letter IATA code; "FLIGHT" = the schedule with a flight number
    E("AIRPORT", [K("IATA_Code"), A("Name"), A("City")])
    E("FLIGHT", [K("FlightNo"), A("SchedDepTime"), A("SchedArrTime"), MV("WeekDay")])
    R("ORIGIN", [("FLIGHT", "N", True), ("AIRPORT", "1", False)])
    R("DESTINATION", [("FLIGHT", "N", True), ("AIRPORT", "1", False)])
    E("DEPARTURE", [PK("FlightDate")], weak=True)
    R("ON_DATE", [("FLIGHT", "1", False), ("DEPARTURE", "N", True)], ident=True)
    E("SEAT", [K("RegNo+SeatNo")], ctx=True)
    E("TICKET", [PK("TicketNo"), A("Class"), A("Price"), A("IssueDate")], weak=True)
    R("TICKET_FOR", [("PASSENGER", "1", False), ("TICKET", "N", True)], ident=True)
    R("ISSUED_ON", [("DEPARTURE", "1", False), ("TICKET", "N", True)], ident=True)
    R("SEATED_IN", [("TICKET", "N", True), ("SEAT", "1", False)])
    R("PURCHASED_BY", [("TICKET", "N", True), ("BUYER", "1", True)])
    E("RESERVATION", [K("ReservationNo"), A("TravelDate"), A("ResStatus")])
    R("RESERVES", [("RESERVATION", "N", True), ("PASSENGER", "1", False)])
    R("RESERVED_FLIGHT", [("RESERVATION", "N", True), ("FLIGHT", "1", False)])
    R("CONVERTED_TO", [("RESERVATION", "1", False), ("TICKET", "1", False)])
    E("BAGGAGE", [K("TagNo"), A("Weight")])
    R("CHECKED_ON", [("TICKET", "1", False), ("BAGGAGE", "N", True)])
    E("LOST_BAGGAGE", [A("ReportDate")])
    ISA.append(dict(sup="BAGGAGE", kind=None, total=False, subs=["LOST_BAGGAGE"], groups=set()))
    E("TRACKING_RECORD", [PK("TrackTime"), A("Location"), A("TrackStatus"), A("Note")], weak=True)
    R("TRACKED_BY", [("LOST_BAGGAGE", "1", True), ("TRACKING_RECORD", "N", True)], ident=True)


VIEWS = [
    ("view1_flight_operations_fleet",
     "Sub-environment 1 (before integration): Flight Operations & Fleet", ops_view,
     ["FLIGHT here = one run of a FLIGHT_PROGRAM on a date (operations vocabulary).",
      "Passengers are called OCCUPANT; flight staff are called CREW.",
      "Gate is only a number recorded on each FLIGHT (GateNo).",
      "AIRPORT is identified by its 4-letter ICAO code.",
      "Max monthly flight hours of a pilot = 90 (operations rule).",
      "Every FLIGHT has at least one CREW member with role 'pilot'.",
      "Grey entities belong to other sub-environments."]),
    ("view2_human_resources",
     "Sub-environment 2 (before integration): Human Resources, Training & Safety", hr_view,
     ["Flight staff are called EMPLOYEE (FLIGHT_EMPLOYEE).",
      "Max monthly flight hours of a pilot = 100 (HR rule).",
      "TotalFlightHours is stored (not derived): frequently accessed (rule 18).",
      "SAFETY_INSPECTOR must be a GROUND_EMPLOYEE; INSTRUCTOR is ground staff or a PILOT.",
      "Grey entities belong to other sub-environments."]),
    ("view3_sales",
     "Sub-environment 3 (before integration): Sales - Passenger, Reservation, Ticket & Baggage", sales_view,
     ["FLIGHT here = the schedule with a flight number (sales vocabulary).",
      "AIRPORT is identified by its 3-letter IATA code.",
      "Passenger, corporate and agency numbers are independent -> BUYER is a category.",
      "Ticket number is unique only per (passenger, departure).",
      "Grey entities belong to other sub-environments."]),
]
