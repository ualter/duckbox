import unittest
from pathlib import Path

from duckbox.registration import (
    assign_relation_names,
    build_initialization_sql,
    normalize_relation_name,
    quote_identifier,
    quote_sql_string,
)


class RelationNamingTests(unittest.TestCase):
    def test_normalizes_examples(self) -> None:
        self.assertEqual(normalize_relation_name("customers.csv"), "customers")
        self.assertEqual(normalize_relation_name("Sales Report.csv"), "sales_report")
        self.assertEqual(normalize_relation_name("2026-sales.csv"), "t_2026_sales")
        self.assertEqual(normalize_relation_name("!!!.csv"), "dataset")

    def test_resolves_collisions_deterministically(self) -> None:
        paths = [
            Path("Sales Report.csv"),
            Path("sales-report.csv"),
            Path("Sales_Report.csv"),
        ]

        relations = assign_relation_names(paths)

        self.assertEqual(
            [relations[path] for path in sorted(paths, key=lambda item: (item.name.casefold(), item.name))],
            ["sales_report", "sales_report_2", "sales_report_3"],
        )

    def test_avoids_collision_with_existing_suffixed_name(self) -> None:
        paths = [Path("foo.csv"), Path("foo-2.csv"), Path("foo_2.csv")]

        relations = assign_relation_names(paths)

        self.assertEqual(set(relations.values()), {"foo", "foo_2", "foo_2_2"})


class SqlRenderingTests(unittest.TestCase):
    def test_quotes_identifiers_and_string_literals(self) -> None:
        self.assertEqual(quote_identifier('a"b'), '"a""b"')
        self.assertEqual(quote_sql_string("/data/a'b.csv"), "'/data/a''b.csv'")

    def test_generates_virtual_views_using_container_paths(self) -> None:
        source = Path("/host/path/Customer Details.csv")

        sql = build_initialization_sql({source: "customer_details"})

        self.assertEqual(
            sql,
            'CREATE VIEW "customer_details" AS '
            "SELECT * FROM read_csv_auto('/data/Customer Details.csv');\n",
        )

    def test_generates_materialized_tables(self) -> None:
        source = Path("orders.csv")

        sql = build_initialization_sql({source: "orders"}, materialize=True)

        self.assertIn('CREATE TABLE "orders" AS', sql)
        self.assertNotIn("CREATE VIEW", sql)

    def test_escapes_quotes_in_source_filename(self) -> None:
        source = Path("Owner's Data.csv")

        sql = build_initialization_sql({source: "owner_s_data"})

        self.assertIn("read_csv_auto('/data/Owner''s Data.csv')", sql)


if __name__ == "__main__":
    unittest.main()