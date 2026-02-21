"""
Module for testing main.py
"""
import os
import pytest
import pandas as pd
from main import open_report
from main import clean_data
from main import translate_df
from main import calc_evaluation
from main import graph_data


def test_open_report_not_found():
    with pytest.raises(SystemExit):
        open_report("not_found_file.xlsx")


def test_open_report_success():
    test_file = 'test_temp.xlsx'
    df_mock = pd.DataFrame({
        'Col1': [1, 2],
        'MAESTRO': ['A', 'B']
        })
    df_mock.to_excel(test_file)

    try:
        df_result = open_report(test_file)
        assert isinstance(df_result, pd.DataFrame)
        assert not df_result.empty
        assert 'MAESTRO' in df_result.columns

    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_clean_data():
    column_names = [f'Col{i}' for i in range(32)]
    column_names[9] = 'MAESTRO' #Make sure column 9 is 'MAESTRO' in project.py in case of an update

    data = [
        ['Dato'] * 32,
        ['Dato'] * 32,
        ['Dato'] * 32,
        ['Dato'] * 32
    ]

    not_cleaned_df = pd.DataFrame(data, columns=column_names)
    not_cleaned_df.at[1, 'MAESTRO'] = None #To test if functions erases this row
    not_cleaned_df.at[2, 'MAESTRO'] = 'Test Name   ' #To test if function strips the name

    cleaned_df = clean_data(not_cleaned_df)

    assert len(cleaned_df.columns) == 14
    assert len(cleaned_df) == 3
    #assert 'MAESTRO' in cleaned_df.columns
    assert cleaned_df.at[2, 'MAESTRO'] == 'Test Name'


def test_translate_df():
    cols = [f'Col{i}' for i in range(14)]
    cols[0] = "MAESTRO"

    data = [
        ['CALIFORNIA', '100001', 'SMITH JHON', 'Excellent', 'Good', 'Excellent',
         'Very Good', 'Fair', 'Poor', 'Excellent', 'Good',
         'Excelente/ Excellent', 3, 'Mala / Poor']
    ]

    test_df = pd.DataFrame(data, columns=cols)

    result_df = translate_df(test_df)

    assert result_df.iloc[0, 3] == 5
    assert result_df.iloc[0, 4] == 3
    assert result_df.iloc[0, 5] == 5
    assert result_df.iloc[0, 6] == 4
    assert result_df.iloc[0, 7] == 2
    assert result_df.iloc[0, 11] == 5
    assert result_df.iloc[0, 12] == 3
    assert result_df.iloc[0, 13] == 1
    assert pd.api.types.is_numeric_dtype(result_df.iloc[:, 3])

def test_calc_evaluation():
    cols = [f'Col{i}' for i in range(14)]
    cols[0] = 'ZONA'
    cols[1] = 'NUMEMPLEADO'
    cols[2] = 'MAESTRO'

    data = [
        ['CALIFORNIA', '10001', 'SMITH JHON', 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5],
        ['CALIFORNIA', '10001', 'SMITH JHON', 3, 4, 3, 4, 3, 4, 3, 4, 3, 4, 3],
        ['CALIFORNIA', '10001', 'SMITH JHON', 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1]
    ]
    df_test = pd.DataFrame(data, columns=cols)

    result_df = calc_evaluation(df_test)

    assert len(result_df) == 1
    assert result_df.at[0, 'MAESTRO'] == 'SMITH JHON'
    assert result_df.iloc[0, 3] == 3
    assert result_df.iloc[0, 4] == 3.67
    assert result_df.at[0, 'EVALUACION FINAL'] == 3.30
    assert str(result_df.at[0, 'NUMEMPLEADO']) == '10001'
    assert result_df.at[0, 'ZONA'] == 'CALIFORNIA'


def test_graph_data():
    cols = ['ZONA', 'NUMEMPLEADO', 'MAESTRO', 'P1', 'P2',
             'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'P10', 'P11', 'EVALUACION FINAL']
    data = [[
        'CALIFORNIA', '999', 'SMITH JHON',
        3.00, 3.67, 3.00, 3.67, 3.00, 3.67,
        3.00, 3.67, 3.00, 3.67, 3.00, 3.30
]]
    df_mock = pd.DataFrame(data, columns=cols)

    expected_filename = 'graficas_maestros/SMITH_JHON.png'

    try:
        graph_data(df_mock)
        assert os.path.exists(expected_filename)
        assert os.path.getsize(expected_filename) > 0

    finally:
        if os.path.exists(expected_filename):
            os.remove(expected_filename)
