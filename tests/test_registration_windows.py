"""Regression tests for the dashboard's registration timing filter."""
import pathlib
import subprocess
import unittest


class RegistrationWindowTests(unittest.TestCase):
    def test_dashboard_registration_windows(self):
        html = (pathlib.Path(__file__).resolve().parents[1] / "site/index.html").read_text(encoding="utf-8")
        helpers = html.split("const registrationWindows=", 1)[1].split("function verifiedOpenCandidates", 1)[0]
        script = "const registrationWindows=" + helpers + r'''

const assert = require("node:assert/strict");
const today = "2026-12-08";
const race = (fields={}) => ({race_date:"2027-07-04",date_source:"https://example.com/entry",status:"no_signal",...fields});
const matches = (r,...selected) => matchesRegistrationWindow(r,selected,today);
const soon = race({entry_open_date:"2026-12-15"});
assert.equal(matches(soon,"opens7"),true);
assert.equal(matches(race({entry_open_date:"2026-12-16"}),"opens7"),false);
assert.equal(matches(race({entry_open_date:"2027-01-07"}),"opens30"),true);
assert.equal(matches(race({entry_open_date:"2027-01-08"}),"opens30"),false);
assert.equal(matches(race({entry_open_date:"2027-03-08"}),"opens90"),true);
assert.equal(matches(race({entry_open_date:"2027-03-09"}),"opens90"),false);
assert.equal(matches(race({entry_open_date:today}),"opens7"),true);
assert.equal(matches(race({entry_open_date:"2026-12-07"}),"opens90"),false);
assert.equal(matches(race({entry_open_date:"2026-12-15",date_source:null}),"opens7"),false);
assert.equal(matches(race({detected:{entry_open_date:{value:"2026-12-15"}}}),"opens7"),false);
const open = race({status:"confirmed_open",entry_open_date:"2026-12-01",entry_close_date:"2026-12-15"});
assert.equal(matches(open,"open"),true);
assert.equal(matches(open,"closes7"),true);
assert.equal(matches(race({...open,entry_close_date:today}),"closes7"),true);
assert.equal(matches(race({...open,entry_close_date:"2026-12-16"}),"closes7"),false);
assert.equal(matches(race({...open,entry_close_date:"2027-01-07"}),"closes30"),true);
assert.equal(matches(race({...open,entry_close_date:"2026-12-07"}),"open","closes7"),false);
assert.equal(matches(race({...open,status:"confirmed_closed"}),"open","closes7"),false);
assert.equal(matches(race({...open,status:"possible_open"}),"open","closes7"),false);
assert.equal(matches(race({...open,race_date:"2026-12-07"}),"open"),false);
assert.equal(matches(race({...open,entry_open_date:"2026-12-15"}),"open"),false);
assert.equal(matches(race({...open,date_source:null}),"closes7"),false);
assert.equal(matches(race({status:"confirmed_closed",entry_open_date:"2026-12-15"}),"opens7"),false);
assert.equal(matches(race(),"awaiting"),true);
assert.equal(matches(race({status:"confirmed_closed"}),"awaiting"),false);
assert.equal(matches(race({status:"confirmed_open"}),"awaiting"),false);
assert.equal(matches(race({race_date:"2026-12-07"}),"awaiting"),false);
assert.equal(matches(soon,"open","opens30"),true);
assert.equal(matches(soon),false);
const closed=race({status:"confirmed_closed"});
assert.equal(matches(closed,...registrationWindows.map(([key])=>key)),true);
const sorted=[race(),race({entry_open_date:"2027-01-01"}),open,soon].sort((a,b)=>compareRegistrationOpening(a,b,today));
assert.deepEqual(sorted.slice(0,2).map(r=>r.entry_open_date),["2026-12-15","2027-01-01"]);

'''
        subprocess.run(["node", "-"], input=script, text=True, check=True)


if __name__ == "__main__":
    unittest.main()
