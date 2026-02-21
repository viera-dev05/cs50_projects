# TEACHERS EVALUATION ANALYZER
## Video Demo:  <[Click here](https://youtu.be/QFrG4psu4Jk)>
## Description:
The following program serves the purpose of automatization of the analisys of the data obtained by the "teachers evaluation" that the students of a Language Centers answer each term.

As for Autumn 2025, the report is given in an Excel sheet with the following specifications:
1. Each row is the answer of any given student
2. The report may contain the data from the 3 language centers
3. Each row contains 34 columns.

## Input Data Structure
| Category | Columns | Description |
| --- | --- | --- |
| **Identification** | A to L | Report IDs, Teacher's Info, and Course info. |
| **Qualitative** | M to X, AF, AG | Likert scale questions (Excellent - Poor). |
| **Quantitative** | Y to AE | Numerical ratings (1 to 5) questions. |
| **Feedback** | AH | Open student comments. |

As the questions from column M to AG are mixed between teacher related questions and course related ones, future updates may be needed to adjust the column mapping if the report format is changed.

## Project Structure
The program has a main function that calls the following 5 functions:

* `open_report()`: tries to open the raw report file
* `clean_data()`: cleans the data striping names and keeping only the needed columns
* `translate_data()`: translates the likert scale questions to numerical values (e.g. 'Excellent' = 5)
* `calc_evaluations()`: calculates averages for each teacher
* `graph_data()`: takes the calculations and makes graphs

The program will create a file named 'evaluacion_{date}.xlsx' and save the images in 'graficas_maestros' path with the names of the teachers as file names.

## Design Choices & Limitations
I thought It would be harder before discovering pandas and matplotlib. The pandas library really makes it easier to make calculations. I struggled a bit with the indexes of the needed columns but nothing to big. Also, I wanted to make graphs for each teacher in different tabs in the same final report .xlsx file, but after some research I found that it was a bit easier with matplotlib graphs, so I changed to image files. The results were more than enough for what I wanted.

## Requirements
### Standard Libraries
* `sys`
* `os`
* `datetime`

### External Libraries (Need installation)
* `pandas`
* `matplotlib`
