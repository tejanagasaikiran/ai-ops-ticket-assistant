import unittest
from assistant import triage
class TestAssistant(unittest.TestCase):
    def test_network_p1(self):
        r=triage("Fibre link down, multiple hosts affected")
        self.assertEqual((r["category"],r["priority"]),("network","P1"))
    def test_safety(self): self.assertEqual(triage("Unsafe cable hazard")["category"],"safety")
if __name__=="__main__": unittest.main()
