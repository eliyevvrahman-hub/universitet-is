import numpy as np
import pandas as pd

from src.analysis import eta_squared
from src.transform import az_title, clean_grades, parse_dates


def test_az_title_handles_dotted_and_dotless_i():
    assert az_title("  İSMAYILOV ") == "İsmayılov"
    assert az_title("ilqar") == "İlqar"
    assert az_title("QASIMOVA") == "Qasımova"


def test_parse_dates_both_formats():
    got = parse_dates(pd.Series(["2005-03-14", "14.03.2005"]))
    assert (got == pd.Timestamp(2005, 3, 14)).all()


def grade(**kw):
    row = dict(telebe_id="S00001", fenn_kodu="ITK101", muellim_id="T001", tedris_ili="2025/2026",
               semestr="payız", semestr_bali="40", imtahan_bali="35", qaib_faizi="5.0", cehd="1")
    return row | kw


def run(*rows):
    return clean_grades(pd.DataFrame(rows, dtype=str), {"S00001", "S00002"}, {"ITK101", "ITK102"})


def test_duplicates_and_codes():
    out, q, rej = run(grade(), grade(), grade(fenn_kodu=" itk102", imtahan_bali="35,0"))
    assert len(out) == 2 and q["Təkrar sətir silindi"] == 1 and rej.empty
    assert out["exam_score"].tolist() == [35, 35]


def test_bad_rows_are_rejected_not_repaired():
    out, _, rej = run(grade(), grade(telebe_id="S99999"), grade(telebe_id="S00002", imtahan_bali="450"),
                      grade(telebe_id="S00002", fenn_kodu="ITK102", imtahan_bali=None))
    assert len(out) == 1 and len(rej) == 3 and rej["reason"].nunique() == 3


def test_last_attempt_wins():
    out, _, _ = run(grade(imtahan_bali="30", cehd="2"), grade(imtahan_bali="10"))
    assert len(out) == 1 and out["exam_score"].item() == 30


def test_eta_squared_limits():
    g = np.array(["a", "a", "b", "b"])
    assert eta_squared(np.array([1., 1., 5., 5.]), g) == 1
    assert eta_squared(np.array([1., 5., 1., 5.]), g) == 0
