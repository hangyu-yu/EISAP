import importlib.util
from pathlib import Path

import numpy as np


_LOADER_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "Functions"
    / "01_Data_read"
    / "read_general_all.py"
)


def _load_read_general_all():
    """Load read_general_all directly without importing GUI/Streamlit package init."""
    spec = importlib.util.spec_from_file_location("read_general_all", _LOADER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.read_general_all


def test_semicolon_csv_european_decimal_comma_and_utf8_bom(tmp_path):
    read_general_all = _load_read_general_all()
    csv_file = tmp_path / "euro_semicolon.csv"
    csv_file.write_text(
        "Freq/Hz;Re(Z)/Ohm;-Im(Z)/Ohm\n"
        "1000,0;0,52;0,12\n"
        "100,0;0,75;0,34\n",
        encoding="utf-8-sig",
    )

    _, df = read_general_all(str(csv_file))

    assert np.allclose(df["Frequency/Hz"].to_numpy(), [1000.0, 100.0])
    assert np.allclose(df["Re/Ohm"].to_numpy(), [0.52, 0.75])
    assert np.allclose(df["Im/Ohm"].to_numpy(), [-0.12, -0.34])


def test_comma_csv_multiword_headers_preserve_column_alignment(tmp_path):
    read_general_all = _load_read_general_all()
    csv_file = tmp_path / "multiword_header.csv"
    csv_file.write_text(
        "Point Number,Frequency (Hz),Z' (Ohm),-Z'' (Ohm),Time (s)\n"
        "1,1000.0,0.52,0.12,0.1\n"
        "2,100.0,0.75,0.34,0.5\n",
        encoding="utf-8",
    )

    _, df = read_general_all(str(csv_file))

    assert np.allclose(df["Frequency/Hz"].to_numpy(), [1000.0, 100.0])
    assert np.allclose(df["Re/Ohm"].to_numpy(), [0.52, 0.75])
    assert np.allclose(df["Im/Ohm"].to_numpy(), [-0.12, -0.34])


def test_tab_and_whitespace_files_with_european_decimal_comma(tmp_path):
    read_general_all = _load_read_general_all()

    dta_file = tmp_path / "peis_eu.dta"
    dta_content = (
        "EXPLAIN\r\n"
        "ZCURVE\tTABLE\r\n"
        "\tPt\tTime\tFreq\tZreal\tZimag\tZsig\tZmod\tZphz\tIdc\tVdc\tIERange\r\n"
        "\t#\ts\tHz\tohm\tohm\tV\tohm\t\xb0\tA\tV\t#\r\n"
        "\t0\t1\t10000,0\t0,50\t-0,02\t1\t0,5004\t-2,29\t-0,001\t0,81\t10\r\n"
        "\t1\t2\t1000,0\t0,65\t-0,15\t1\t0,6671\t-12,99\t-0,001\t0,81\t10\r\n"
    )
    dta_file.write_bytes(dta_content.encode("cp1252"))

    _, df_dta = read_general_all(str(dta_file))
    assert np.allclose(df_dta["Frequency/Hz"].to_numpy(), [10000.0, 1000.0])
    assert np.allclose(df_dta["Re/Ohm"].to_numpy(), [0.50, 0.65])
    assert np.allclose(df_dta["Im/Ohm"].to_numpy(), [-0.02, -0.15])

    txt_file = tmp_path / "whitespace_eu.txt"
    txt_file.write_text(
        "Freq/Hz   Re(Z)/Ohm   Im(Z)/Ohm\n"
        "1000,0   0,52   -0,12\n"
        "100,0   0,75   -0,34\n",
        encoding="utf-8",
    )

    _, df_txt = read_general_all(str(txt_file))
    assert np.allclose(df_txt["Frequency/Hz"].to_numpy(), [1000.0, 100.0])
    assert np.allclose(df_txt["Re/Ohm"].to_numpy(), [0.52, 0.75])
    assert np.allclose(df_txt["Im/Ohm"].to_numpy(), [-0.12, -0.34])


def test_existing_formats_regression(tmp_path):
    read_general_all = _load_read_general_all()

    # 1. BioLogic-style .mpt with dot decimals and timestamp column
    mpt_dot = tmp_path / "biologic_dot.mpt"
    mpt_dot.write_bytes(
        (
            "EC-Lab ASCII FILE\r\n"
            "Nb header lines : 4\r\n"
            "\r\n"
            "freq/Hz\tRe(Z)/Ohm\t-Im(Z)/Ohm\t|Z|/Ohm\tPhase(Z)/deg\ttime/s\r\n"
            "1000.0\t0.52\t0.12\t0.5337\t-12.99\t07/08/2024 10:38:41.9181\r\n"
            "100.0\t0.75\t0.34\t0.8235\t-24.38\t07/08/2024 10:38:42.2201\r\n"
        ).encode("cp1252")
    )
    _, df_mpt_dot = read_general_all(str(mpt_dot))
    assert np.allclose(df_mpt_dot["Frequency/Hz"].to_numpy(), [1000.0, 100.0])
    assert np.allclose(df_mpt_dot["Re/Ohm"].to_numpy(), [0.52, 0.75])
    assert np.allclose(df_mpt_dot["Im/Ohm"].to_numpy(), [-0.12, -0.34])

    # 2. BioLogic-style .mpt with European decimal commas and timestamp column
    mpt_comma = tmp_path / "biologic_comma.mpt"
    mpt_comma.write_bytes(
        (
            "EC-Lab ASCII FILE\r\n"
            "Nb header lines : 4\r\n"
            "\r\n"
            "freq/Hz\tRe(Z)/Ohm\t-Im(Z)/Ohm\t|Z|/Ohm\tPhase(Z)/deg\ttime/s\r\n"
            "1000,0\t0,52\t0,12\t0,5337\t-12,99\t07/08/2024 10:38:41.9181\r\n"
            "100,0\t0,75\t0,34\t0,8235\t-24,38\t07/08/2024 10:38:42.2201\r\n"
        ).encode("cp1252")
    )
    _, df_mpt_comma = read_general_all(str(mpt_comma))
    assert np.allclose(df_mpt_comma["Frequency/Hz"].to_numpy(), [1000.0, 100.0])
    assert np.allclose(df_mpt_comma["Re/Ohm"].to_numpy(), [0.52, 0.75])
    assert np.allclose(df_mpt_comma["Im/Ohm"].to_numpy(), [-0.12, -0.34])

    # 3. Zahner-style whitespace file with impedance/Ohm and Phase/deg
    zahner_txt = tmp_path / "zahner.txt"
    zahner_txt.write_text(
        "File.......:  synthetic\n"
        "Number   Frequency/Hz   impedance/Ohm   Phase/deg   Significance\n"
        "   1      1.0000e+03     1.0000e+00       -30.00       0.999\n"
        "   2      1.0000e+02     2.0000e+00       -45.00       0.998\n",
        encoding="utf-8",
    )
    _, df_zahner = read_general_all(str(zahner_txt))
    assert np.allclose(df_zahner["Frequency/Hz"].to_numpy(), [1000.0, 100.0])
    assert np.allclose(df_zahner["Re/Ohm"].to_numpy(), [np.cos(np.deg2rad(-30.0)), 2.0 * np.cos(np.deg2rad(-45.0))])
    assert np.allclose(df_zahner["Im/Ohm"].to_numpy(), [np.sin(np.deg2rad(-30.0)), 2.0 * np.sin(np.deg2rad(-45.0))])

    # 4. Standard comma-delimited CSV with dot decimals
    std_csv = tmp_path / "standard_us.csv"
    std_csv.write_text(
        "Frequency/Hz,Re(Z)/Ohm,-Im(Z)/Ohm\n"
        "1000.0,0.52,0.12\n"
        "100.0,0.75,0.34\n",
        encoding="utf-8",
    )
    _, df_std_csv = read_general_all(str(std_csv))
    assert np.allclose(df_std_csv["Frequency/Hz"].to_numpy(), [1000.0, 100.0])
    assert np.allclose(df_std_csv["Re/Ohm"].to_numpy(), [0.52, 0.75])
    assert np.allclose(df_std_csv["Im/Ohm"].to_numpy(), [-0.12, -0.34])
