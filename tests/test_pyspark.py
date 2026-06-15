import unittest
from pyspark.sql import SparkSession


class TestPySparkTransformations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spark = (
            SparkSession.builder.appName("TestCustomerJourney")
            .master("local[2]")
            .getOrCreate()
        )

    @classmethod
    def tearDownClass(cls):
        cls.spark.stop()

    def test_spark_session_active(self):
        self.assertIsNotNone(self.spark)
        df = self.spark.createDataFrame([{"test": 1}])
        self.assertEqual(df.count(), 1)


if __name__ == "__main__":
    unittest.main()
