import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# my own tests below


def test_round_up_kg_cases():
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4
    assert billing.round_up_kg(2.3) == 3


def test_chargeable_weight_uses_higher():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_formatted():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_boundaries():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_no_shared_default():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert len(first) == 1
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_includes_first_line():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500,
        "discount": 275,
        "gst": 940,
        "total": 6165,
    }
    assert billing.invoice_total([{"amount": 4000}]) == {
        "subtotal": 4000,
        "discount": 0,
        "gst": 720,
        "total": 4720,
    }
    assert billing.invoice_total([]) == {
        "subtotal": 0,
        "discount": 0,
        "gst": 0,
        "total": 0,
    }


def test_binary_search_missing_and_empty():
    assert algorithms.binary_search([3, 8, 15, 21, 34, 55], 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_stable_and_non_mutating():
    orig = [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort(orig) == [3, 7, 7, 19, 25, 42]
    assert orig == [42, 7, 19, 7, 3, 25]

    rows = [
        ("VPS1003", "Karur"),
        ("VPS1001", "Madurai"),
        ("VPS1002", "Thanjavur"),
        ("VPS1011", "Madurai"),
        ("VPS1005", "Kumbakonam"),
    ]
    sorted_rows = algorithms.merge_sort(rows, key=lambda r: r[1])
    madurai_ids = [r[0] for r in sorted_rows if r[1] == "Madurai"]
    assert madurai_ids == ["VPS1001", "VPS1011"]


def test_find_duplicates_and_top_k_heaviest():
    dups = algorithms.find_duplicates(
        ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    )
    assert dups == ["VPS1002", "VPS1005"]

    parcels = [
        ("VPS1001", 2.5),
        ("VPS1003", 12),
        ("VPS1012", 18.4),
        ("VPS1013", 12),
    ]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert len(algorithms.top_k_heaviest(parcels, 20)) == 4


def test_shortest_route_cases():
    g = algorithms.build_graph(
        [
            ("Tiruchirappalli", "Dindigul", 100),
            ("Dindigul", "Madurai", 65),
            ("Ramanathapuram", "Rameswaram", 55),
        ]
    )
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Rameswaram") == (None, [])
    assert algorithms.shortest_route(g, "Madurai", "Madurai") == (0, ["Madurai"])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(g, "Trichy", "Madurai")


def test_fragile_inherits_standard_and_charges():
    p = models.make_parcel("VPS1003", " Arul Pharma ", "Karur", 12, "fragile")
    assert isinstance(p, models.FragileParcel)
    assert isinstance(p, models.StandardParcel)
    assert p.sender == "Arul Pharma"
    assert p.charge() == 305


@pytest.mark.parametrize(
    "pid,sender,dest,wt,svc",
    [
        ("VPS12", "A", "B", 5, "standard"),
        ("VPS1001", "   ", "B", 5, "standard"),
        ("VPS1001", "A", "B", 0, "standard"),
        ("VPS1001", "A", "B", 30.5, "standard"),
        ("VPS1001", "A", "B", True, "standard"),
        ("VPS1001", "A", "B", "5", "standard"),
        ("VPS1001", "A", "B", 5, "overnight"),
    ],
)
def test_parcel_validation_errors(pid, sender, dest, wt, svc):
    with pytest.raises(ValueError):
        models.make_parcel(pid, sender, dest, wt, svc)


def test_parcel_status_transitions_and_errors():
    p = models.make_parcel("VPS1001", "A", "B", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()
    p.advance()
    p.advance()
    p.advance()
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        p.advance()


def test_hub_operations_and_revenue():
    hub = models.Hub("Tiruchirappalli")
    p1 = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    p2 = models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "Express")
    hub.add(p1)
    hub.add(p2)
    assert len(hub) == 2
    assert hub.total_revenue() == 190
    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "C", "Karur", 1, "standard"))
    assert hub.find("VPS9999") is None
    assert [p.parcel_id for p in hub.parcels_for("Madurai")] == ["VPS1001"]
    p2.advance()
    p2.mark_returned()
    assert hub.total_revenue() == 100
    assert hub.count_by_status() == {"BOOKED": 1, "RETURNED": 1}


def test_load_bookings_rejected_lines_and_export(tmp_path, capsys):
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [r["line"] for r in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"

    out_file = tmp_path / "nested" / "report.json"
    rc = vps.main(["export", "data/bookings.csv", str(out_file)])
    assert rc == 0
    assert out_file.exists()
    assert f"Wrote {out_file} (11 parcels)" in capsys.readouterr().out


def test_route_and_error_commands(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert "Tiruchirappalli -> Dindigul -> Madurai (165 km)" in capsys.readouterr().out

    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert "No route from Tiruchirappalli to Rameswaram" in capsys.readouterr().out

    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert "Error: Unknown town: Trichy" in capsys.readouterr().err

    assert vps.main(["summary", "missing.csv"]) == 1
    assert "Error: file not found: missing.csv" in capsys.readouterr().err
