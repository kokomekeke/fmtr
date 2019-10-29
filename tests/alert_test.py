import unittest

from fmeter.common import Alert, ArrayAlert


class AlertTestCase(unittest.TestCase):

    def test_optional_max_limit(self):
        alert = Alert(min_param='min', max_param='max', name='value')

        self.assertTrue(alert.has_max_limit(dict(
            max=2.0
        )))

        self.assertFalse(alert.has_max_limit(dict()))
        self.assertFalse(alert.has_max_limit(dict(max=None)))

    def test_optional_min_limit(self):
        alert = Alert(min_param='min', max_param='max', name='value')

        self.assertTrue(alert.has_min_limit(dict(
            min=1.0
        )))

        self.assertFalse(alert.has_min_limit(dict()))
        self.assertFalse(alert.has_min_limit(dict(min=None)))

    def test_alert_interval_limit(self):
        alert = Alert(min_param='min', max_param='max', name='value')

        parameters = dict(
            min=50.0,
            max=150.0,
        )

        data_normal = dict(value=100.0)
        status_normal = alert.tolerance_decision(parameters=parameters,data=data_normal)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)

        data_over = dict(value=200.0)
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_over)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_OVER)

        data_under = dict(value=0.0)
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_under)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_UNDER)

    def test_alert_no_limit(self):
        alert = Alert(min_param='min', max_param='max', name='value')

        parameters = dict()

        data_normal = dict(value=100.0)
        status_normal = alert.tolerance_decision(parameters=parameters,data=data_normal)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)

        data_over = dict(value=200.0)
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_over)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)

        data_under = dict(value=0.0)
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_under)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)


class ArrayAlertTestCase(unittest.TestCase):

    def test_optional_max_limit(self):
        alert = ArrayAlert(min_param='min', max_param='max', name='value')

        self.assertTrue(alert.has_max_limit(dict(
            max=2.0
        )))

        self.assertFalse(alert.has_max_limit(dict()))

    def test_optional_min_limit(self):
        alert = ArrayAlert(min_param='min', max_param='max', name='value')

        self.assertTrue(alert.has_min_limit(dict(
            min=1.0
        )))

        self.assertFalse(alert.has_min_limit(dict()))

    def test_alert_interval_limit(self):
        alert = ArrayAlert(min_param='min', max_param='max', name='value')

        parameters = dict(
            min=50.0,
            max=150.0,
        )

        data_normal = dict(value=[100.0, 110.0])
        status_normal = alert.tolerance_decision(parameters=parameters,data=data_normal)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)

        data_over = dict(value=[100.0, 200.0])
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_over)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_OVER)

        data_under = dict(value=[100.0, 0.0])
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_under)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_UNDER)

    def test_alert_no_limit(self):
        alert = ArrayAlert(min_param='min', max_param='max', name='value')

        parameters = dict()

        data_normal = dict(value=[100.0, 110.0])
        status_normal = alert.tolerance_decision(parameters=parameters,data=data_normal)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)

        data_over = dict(value=[100.0, 200.0])
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_over)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)

        data_under = dict(value=[100.0, 0.0])
        status_normal = alert.tolerance_decision(parameters=parameters, data=data_under)
        self.assertEqual(status_normal, Alert.TOLERANCE_DECISION_TYPE_NORMAL)


if __name__ == '__main__':
    unittest.main()