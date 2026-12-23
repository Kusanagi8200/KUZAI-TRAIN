import unittest
from tools import integration_qualification as audit

class IntegrationQualificationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(audit.validate(dict(audit.EXPECTED)), audit.EXPECTED)

    def test_every_metric_required(self):
        for key in audit.METRICS:
            data = dict(audit.EXPECTED)
            del data[key]
            with self.assertRaises(ValueError):
                audit.validate(data)

    def test_every_metric_exact(self):
        for key in audit.METRICS:
            data = dict(audit.EXPECTED)
            data[key] += 1
            with self.assertRaises(ValueError):
                audit.validate(data)

    def test_extra_field_denied(self):
        with self.assertRaises(ValueError):
            audit.validate(dict(audit.EXPECTED, TRAINING_AUTHORIZED=1))

    def test_boolean_denied(self):
        with self.assertRaises(ValueError):
            audit.validate(dict(audit.EXPECTED, OPERATOR_EVIDENCE=True))
