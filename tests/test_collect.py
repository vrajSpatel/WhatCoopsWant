import pytest

from coops.collect import collect


def test_copies_files_and_leaves_source_alone(tmp_path):
    source = tmp_path / "jobs"
    posting = source / "Software" / "Acme_auto" / "job_description.txt"
    posting.parent.mkdir(parents=True)
    posting.write_text("hello")
    loose = source / "Beta_auto" / "job_description.txt"
    loose.parent.mkdir()
    loose.write_text("hi")

    rows = collect([source], tmp_path / "raw")

    by_company = {r["company_folder"]: r for r in rows}
    assert by_company["Acme"]["role_group"] == "Software"
    assert by_company["Beta"]["role_group"] == "Other"
    assert (tmp_path / "raw" / f"{by_company['Acme']['file_id']}.txt").read_text() == "hello"
    assert posting.read_text() == "hello"
    assert [r["file_id"] for r in collect([source], tmp_path / "raw")] == [r["file_id"] for r in rows]


def test_refuses_to_write_inside_the_source(tmp_path):
    with pytest.raises(ValueError):
        collect([tmp_path], tmp_path / "raw")
