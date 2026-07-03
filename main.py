"""
Module that reads the teachers evaluation report in .xlsx,
analize the data, makes a report and graphs the results.

Note: july 2026, this is version 2, with modified columns and calculations because
the EXCEL report was changed in 2026-1
"""
import os
import sys
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt


def main():
    """
    Main function.
    Opens de raw xlsx file, cleans the data, makes sure the values are un
    numeric format, keeps only the needed columns, make average calulations
    and saves a new xlsx file with the needed calculations.
    """
    report_name = input('File name: ')
    #Create DataFrame Object with the raw xlsx file
    df = open_report(report_name)

    #Clean the df. Keep only the needed columns.
    clean_df = clean_data(df)

    # As of 2026-1 term, the columns in clean_df are as follows:
    # Columns 0, 1, 2 are the teachers info
    # Columns 3 to 11 and 13 are likert style questions
    # Column 12 is a numerical value question


    #Translates the likert style questions to numeric values
    translated_df = translate_df(clean_df)
    #translated_df.to_excel('translated_file.xlsx') #Just for testing this file is not needed

    #Does de main calculations
    calculated_df = calc_evaluation(translated_df)

    #Creates the report
    if not os.path.exists('reportes'):
        os.makedirs('reportes')
    date = datetime.now().strftime('%Y-%m-%d')
    calculated_df.to_excel(f'reportes/evaluacion_{date}.xlsx')

    #Adds graphs
    graph_data(calculated_df)


def open_report(report_name):
    """
    Function that tries to open the .xlsx file.
    If no extension was added, adds the extension automatically.
    Exits if file not found error is raised.

    :param report_name: str - name of the xlsl file
    :returns: pandas.DataFrame object - the xlsl data
    """
    if '.xlsx' in report_name:
        try:
            df = pd.read_excel(report_name)
            return df
        except FileNotFoundError:
            sys.exit('File not found')

    else:
        try:
            df = pd.read_excel(report_name + '.xlsx')
            return df
        except FileNotFoundError:
            sys.exit('File not found')


def clean_data(df):
    """
    Function that keeps only the teachers relevant data.
    Drops the columns related to IDs and courses info.

    :param data_frame: pandas.DataFrame object - the raw data
    :returns: pandas.DataFrame object - the data with the needed columns
    """
    df.columns = df.columns.str.strip()

    # Strip whitespace from every string cell
    object_cols = df.select_dtypes(include=["object", "string"]).columns
    df[object_cols] = df[object_cols].apply(lambda col: col.str.strip())

    #Column numbers should be updated if any update to the report is done
    #This columns are for 2026-1 term
    # Columns 1, 2 and 9 are teachers info. 10 tru 29 are questions, 30 is not included
    index = [1, 2, 9] + list(range(10, 30))
    cols_needed = df.columns[index]
    filtered_data = df[cols_needed]

    #Drops a row if there is no teacher who assign the ratings to
    filtered_data = filtered_data.dropna(subset=['Profesor'])

    return filtered_data


def translate_df(df):
    """
    Function that translates de likert style questions to numeric value.
    For example 'Excelent' = 5 point

    :param df: pandas.DataFrame objetc - DataFrame with only the needed columns
    :returns: pandas.DataFrame objetc - data with translated values
    """
    likert_dict = {
        'Muy de acuerdo' : 5, 
        'De acuerdo' : 4,
        'Neutral' : 3, 
        'En desacuerdo' : 2,
        'Muy en desacuerdo' : 1, 
    }

    # This dictionary was not used in 2026-1
    overall_dict = {
        'Excelente/ Excellent' : 5, #Without space after Excelente
        'Muy buena / Very Good' : 4,
        'Buena / Good' : 3,
        'Aceptable / Fair' : 2,
        'Mala / Poor' : 1,
    }
    translated_df = df.replace(likert_dict).replace(overall_dict)
    translated_df.index.name = 'ID_REPORTE'

    #Just in case, assuring numbers are not str
    question_cols = df.columns[3:]
    for column in question_cols:
        translated_df[column] = pd.to_numeric(translated_df[column], errors='coerce')
    
    return translated_df


def calc_evaluation(df):
    """
    Fuction that makes the main calculations.
    As of 2026-1 term, the columns in df are as follows:
        Columns 0, 1, 9, are the teachers info and final comment
        Columns 10 to 29 are likert style questions


    :param df: pandas.DataFrame objetc - DataFrame with only the needed columns
    :returns: pandas.DataFrame objetc - Data with averages calculated
    """

    #Setting up the rows rules.
    #As the data does not show the teachers 'ZONA' (zone) but instead the students's,
    #the 'ZONA' rule will try to guess teacher's zone based on the most frequent 'ZONA'
    question_cols = df.columns[3:]
    rules = {
        'zona' : lambda x: x.mode()[0],
        'num empleado' : 'first',
    }
    #Adding the questions columns to rules
    for column in question_cols:
        rules[column] = 'mean'

    #Averaging rows
    calculated_data = df.groupby('Profesor', as_index=False).agg(rules)
    calculated_data.index.name = 'ID_REPORTE'

    #Adding the last column for average of averages
    calculated_data['EVALUACION FINAL'] = calculated_data[question_cols].mean(axis=1)
    calculated_data = calculated_data.round(2)
    
    return calculated_data


def graph_data(df):
    """
    Opens the calculated DataFrame and adds Graphs to it

    :param df: pandas.DataFrame objetc - the data to be graphed
    :returns: None
    """
    #Creates a folder for the graphs
    if not os.path.exists('graficas_maestros'):
        os.makedirs('graficas_maestros')

    #Naming the questions. Shorts for saving space
    question_labels = [f'P{i+1}' for i in range(20)] + ['Promedio']

    # 20 questions skyblue and 1 average orange
    colors = ['skyblue'] * 20 + ['orange']

    for _, row in df.iterrows():
        teachers_name = row['Profesor']
        values = [row[col] for col in df.columns[3:24]]

        #Creates the blank page
        plt.figure(figsize=(10, 6))

        #Creates the bars
        bars = plt.bar(question_labels, values, color=colors, edgecolor='navy')
        plt.bar_label(bars, padding=3, fmt='%.2f', fontsize=9)

        #Configuring details
        plt.title(f'Evaluación Docente: {teachers_name}', fontsize=14)
        plt.xlabel('Preguntas', fontsize=12)
        plt.ylabel('Calificación (1-5)', fontsize=12)
        #Finding the minimum value
        val_min = min(values)
        lower_limit = max(0, val_min - 0.25)
        plt.ylim(lower_limit, 5)
        plt.grid(axis='y', linestyle='--', alpha=0.7)

        #Saving the image
        #Replacing spaces. Was suggested by coworker for compatibility
        file_name = f"graficas_maestros/{teachers_name.replace(' ', '_')}.png"
        plt.savefig(file_name)

        #Closing the file, saving RAM
        plt.close()


if __name__ == '__main__':
    main()
