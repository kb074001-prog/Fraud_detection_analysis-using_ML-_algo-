import os
import sys
import json
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import app
from utils.database import init_db, get_statistics, insert_prediction, get_history, delete_record
from utils.ml_utils import load_model, predict_message, load_metrics


class DiagnoseAITestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config['TESTING'] = True
        cls.client = app.test_client()
        cls.model = load_model()
        cls.metrics = load_metrics()

    def test_01_model_loading_and_metrics(self):
        self.assertIsNotNone(self.model, "ML model pipeline must load successfully")
        self.assertIsNotNone(self.metrics, "Metrics file must exist and be loadable")
        self.assertIn("accuracy", self.metrics)
        self.assertGreater(self.metrics["accuracy"], 95.0, "Accuracy should exceed 95%")
        print(f"[TEST 1 PASS] Model loaded with {self.metrics['accuracy']}% accuracy")

    def test_02_spam_prediction_and_probability(self):
        sample_spam = "WINNER!! As a valued network customer you have won a £1,000 cash reward! Call 09061701461 now."
        res = predict_message(self.model, sample_spam)
        self.assertEqual(res['predicted_class'], 'SPAM')
        self.assertTrue(res['is_spam'])
        self.assertGreater(res['spam_probability'], 80.0)
        self.assertLess(res['ham_probability'], 20.0)
        self.assertEqual(res['confidence'], res['spam_probability'])
        print(f"[TEST 2 PASS] SPAM prediction verified: {res['spam_probability']}% spam prob")

    def test_03_ham_prediction_and_probability(self):
        sample_ham = "Hey John, can you please review the meeting agenda for tomorrow morning at 10 AM?"
        res = predict_message(self.model, sample_ham)
        self.assertEqual(res['predicted_class'], 'NOT SPAM')
        self.assertFalse(res['is_spam'])
        self.assertGreater(res['ham_probability'], 80.0)
        self.assertLess(res['spam_probability'], 20.0)
        self.assertEqual(res['confidence'], res['ham_probability'])
        print(f"[TEST 3 PASS] HAM prediction verified: {res['ham_probability']}% ham prob")

    def test_04_html_website_routes(self):
        routes = ['/', '/dashboard', '/detection', '/model-info', '/performance', '/history', '/settings']
        for route in routes:
            response = self.client.get(route)
            self.assertEqual(response.status_code, 200, f"Route {route} should return 200 OK")
            self.assertIn(b'DIAGNOSE AI', response.data, f"Route {route} should contain DIAGNOSE AI branding")
        print(f"[TEST 4 PASS] All 7 HTML website routes returned 200 OK with branding")

    def test_05_api_predict_endpoint_valid(self):
        payload = {"message": "URGENT! Claim your complimentary flight tickets today by clicking here!"}
        response = self.client.post('/api/predict', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('predicted_class', data)
        self.assertIn('spam_probability', data)
        self.assertIn('ham_probability', data)
        self.assertIn('confidence', data)
        self.assertIn('message_id', data)
        self.assertIsInstance(data['message_id'], int)
        print(f"[TEST 5 PASS] API /api/predict succeeded with message_id #{data['message_id']}")

    def test_06_api_predict_input_validation(self):
        # Empty string
        res1 = self.client.post('/api/predict', data=json.dumps({"message": "   "}), content_type='application/json')
        self.assertEqual(res1.status_code, 400)
        
        # Missing payload
        res2 = self.client.post('/api/predict', data=json.dumps({}), content_type='application/json')
        self.assertEqual(res2.status_code, 400)

        # None / invalid
        res3 = self.client.post('/api/predict', data="not json", content_type='application/json')
        self.assertEqual(res3.status_code, 400)
        print("[TEST 6 PASS] Input validation properly returns 400 Bad Request for empty/invalid inputs")

    def test_07_api_statistics_endpoint(self):
        response = self.client.get('/api/statistics')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        stats = data['statistics']
        self.assertGreater(stats['total_messages'], 0)
        self.assertIn('total_spam', stats)
        self.assertIn('total_ham', stats)
        self.assertIn('spam_rate', stats)
        self.assertIsInstance(stats['activity'], list)
        print(f"[TEST 7 PASS] Statistics endpoint returned {stats['total_messages']} total records, {stats['spam_rate']}% rate")

    def test_08_api_history_pagination_and_filter(self):
        # All records
        res_all = self.client.get('/api/history?page=1&limit=5')
        self.assertEqual(res_all.status_code, 200)
        data_all = json.loads(res_all.data)
        self.assertTrue(data_all['success'])
        self.assertLessEqual(len(data_all['records']), 5)

        # Spam filter
        res_spam = self.client.get('/api/history?filter=spam')
        data_spam = json.loads(res_spam.data)
        for r in data_spam['records']:
            self.assertEqual(r['prediction'], 'SPAM')

        # Ham filter
        res_ham = self.client.get('/api/history?filter=ham')
        data_ham = json.loads(res_ham.data)
        for r in data_ham['records']:
            self.assertIn(r['prediction'], ['NOT SPAM', 'HAM'])
        print("[TEST 8 PASS] History pagination and Spam/Ham filters functioning correctly")

    def test_09_api_history_deletion(self):
        # Insert a temporary test record
        record_id = insert_prediction("Temporary test message to delete", "NOT SPAM", 5.0, 95.0, 95.0)
        self.assertIsNotNone(record_id)

        # Delete it via API
        del_res = self.client.delete(f'/api/history/{record_id}')
        self.assertEqual(del_res.status_code, 200)
        del_data = json.loads(del_res.data)
        self.assertTrue(del_data['success'])

        # Verify it cannot be deleted again (404)
        del_res_again = self.client.delete(f'/api/history/{record_id}')
        self.assertEqual(del_res_again.status_code, 404)
        print(f"[TEST 9 PASS] History record #{record_id} inserted, deleted, and 404 verified on subsequent delete")

    def test_10_api_performance_endpoint(self):
        response = self.client.get('/api/performance')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        metrics = data['metrics']
        self.assertEqual(metrics['accuracy'], self.metrics['accuracy'])
        self.assertIn('confusion_matrix', metrics)
        print("[TEST 10 PASS] /api/performance matches actual evaluation metrics exactly")


if __name__ == '__main__':
    unittest.main()
