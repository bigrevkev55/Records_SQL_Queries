#Author:  Kevin Thomas, Registrar
#Date:    December, 2021
#Purpose: This program cleans up the emailed CPoS report from TSD, puts the standard
#               commments on the second tab, and makes it easier for the daily CPoS Report to be worked.
#               Multiple days files can be imported in this program and the duplicates will be removed.  
 
#Directions:  1.  Download the CPoS file(s) in .csv format
#             2.  Follow the prompts on the program.  It's best to choose yes when asked
#                  if you want to import multiple files,even if you are only importing a single file.  
#             3.  The program will create a .xlsx file.  
#             4.  Be sure to delete the original .csv file that was used so that it doesn't get pulled into  future reports.
 
#Edits:  0.  Various edits to comments as approved by Finacial Aid office and requested
#            by Grad Spec....kt. 05.15.2024
#        1.  Removed prompt that asked if multiple CSVs would need to be imported and set the file to pull in
#            all CSVs in the directory....kt...10.23.2025
#        2.  Rearranged columns, added "Grade" column, programmed the output on include a pre-filled 
#            comment on students that have been recently graded...kt....10.23.2025 
#        3.  Removed "Can't/Can Pay" from comments section per request from Interim Financial Aid Director, Keri Laprairie and made other minor punction changes....kt...2/9/26
#        4.  Added the FYE column ...kt and mt..7/21/26

 
import os
from openpyxl.utils.cell import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet
import pandas as pd
from pandas import ExcelWriter
from pandas.io.parsers import read_csv
from xlsxwriter import *
import openpyxl as opxl
 
 
def createMergedMultipleCampsFile(FileList, termcode, nextdir2):
    #print('\nThe file(s) have been imported into the program.  Press enter to continue: ')
    #input()
 
    cwd = os.getcwd()  # Current Working Dirctory
    #nextdir =  termcode
    #nextdir2 = input('Enter the month of the folder in which you want the merged file to be saved, (usually the current month):  ').capitalize()
    path = os.path.join(cwd, termcode, nextdir2)
 
    df_list = []
    for f in FileList:
        f = os.path.join(path, f)
        df = read_csv(f)
        df_list.append(df)
 
    mergedFile = pd.concat(df_list)
 
    mergedFile = pd.DataFrame(data=mergedFile)
 
    comments = {'Course/reason': ['Not Required course', 'NSCC 1010',
                          'Lower level math that is prereq for MATH 1910 sequence',
                          'Lower level math that is prereq for MATH sequence',
                          'Lower level math that is prereq for Math sequence, 2nd degree',
                         'Lower level math that is prereq for Science sequence', 'Repeat, 2nd attempt at class',
                        'Repeat replacing transfer class', 'repeat that is beyond 2nd attempt (change number to match)',
                        'Course that has been routinely subbed by dean, email dean',
                        'GPA below 2.0 and being used to boost', 'Required for residency',
                        'When an exception has been added to force class into correct slot (ex. Health Sciences UNPA)', 'CPoS pulled class to report in error-possible change after report ran', 'Required for Degree but student dropped it', 'Class is required change to Banner or DW needs to be made by Records', 'Class is required, Change made to Banner for 2nd Degree', '1st 7 week, student failed', '1st 7 week, was required', 'Accelerated course; student earned failing grade', 'Student has pre-registered in subsequent term for the same class', 'In program; same term repeat', 'MUS 1010 is hidden prereq for MUS 1070 for AFA Music majors'], 'Comment': [
        'Not required for degree', 'Is required; FYE added to SGASADD & DW updated', 'Is required; hidden prereq for Math 1910 sequence', 'Is required; hidden prereq for Math sequence', 'Is required; hidden prereq for Math sequence in 2nd degree', 'Is required; hidden prereq for required Science sequence', 'Is required; ______ term is a repeat attempt', 'Is required; will replace transfer grade', 'Is required; ______  ________ is _______ attempt', 'Required for Degree, Substituiton incoming from Dean', 'Is Required; Repeat being used to boost GPA to minimum 2.0', 'Is required, needed to meet residency', 'Is required, DW has been updated', 'Is required; DW is showing correctly', 'Is required, student dropped class', 'Is required, DW is being corrected', 'Is required, DW is showing correctly, 2ND MAJOR CORRECTED', '1st 7 week, was required, student failed course', '1st 7 weeks, was required for degree', 'Required; 7 week course-student failed', 'Is in program - currently registered xx term', 'Required course - 2nd part of term repeat of 1st part of term course', 'Is Required; hidden prereq for MUS 1070']}
    comments = pd.DataFrame(data=comments)
 
    # Get the columns from the DataFrame that are wanted on the report
    mergedFile = mergedFile.iloc[:, :]
 
    cols = list(mergedFile.columns.values)
    mergedFile = mergedFile[
    [cols[0], cols[1], cols[2], cols[3], cols[4], cols[5], cols[6], cols[7],
     cols[8], cols[11], cols[13], cols[14], cols[15], cols[16], cols[19], cols[47], cols[49]]]
 
    # Ensure expected columns exist before renaming
    expected_raw_columns = [
        'stu_id', 'stu_sort_name', 'cpos_term', 'course', 'crn', 'grade', 'repeat_code', 'repeat_count', 'stu_program', 'concentration', 'stvcoll_desc', 'FYE'
        ]
 
    for col in expected_raw_columns:
        if col not in mergedFile.columns:
            mergedFile[col] = ''
 
 
    mergedFile = mergedFile.rename(
        columns={'stu_id': "A Number",
            'stu_sort_name': "Name",
            'cpos_term': "Term",
            'course': "Course",
            'crn': "CRN",
            'grade': "Grade",
            'repeat_code': "Repeat?",
            'repeat_count': "Repeat Count",
            'stu_program': "Program",
            'concentration': "Concentration",
            'stvcoll_desc': 'STVCOLL Desc',
            'FYE': "FYE?"
        }
    )
    mergedFile['Comment'] = '  '
 
    # Remove duplicate records (exculding activity date) from the file
    unDuplicated = mergedFile.drop_duplicates(subset=["A Number", "Name", "Term", "Course", "CRN", "Grade", "Repeat?", "Repeat Count", "Program", "Concentration", 'STVCOLL Desc', "FYE?"], keep='last')
 
    #Add pre-filled comment for previously reported classes that have been graded
    unDuplicated.loc[unDuplicated['Grade'].notna(), 'Comment'] = 'Previously Reported, Now Graded'
 
    #Tell the user that the unduplicated report has been created, allow them to preview
    input('\nThe unduplicated report has now been created.  The most recent record was kept and all previous duplicated records were removed.  Press enter to see a preview:  ')
    print(unDuplicated)
    print('\nAfter reviewing the preview, press enter to continue:  ')
    input()
 
    # Write DataFrame to Excel File
    file_name = input('Enter the name you wish to give the merged file:  ').strip()
    if not file_name:
        print("ERROR:  File name cannot be empty.")
        return
    if not file_name.endswith('.xlsx'):
        file_name = file_name+'.xlsx'
    else:
        pass
 
    writer = pd.ExcelWriter(file_name)
    with writer as writer:
        unDuplicated.to_excel(writer, sheet_name="Merged CPoS", index=False)
        comments.to_excel(writer, sheet_name="Comments", index=False)
 
    # change the dirctory to the proper location from the CPoS general directory
    source = os.path.join(cwd, file_name)
    destination = os.path.join(cwd, termcode, nextdir2, file_name)
    os.rename(source, destination)
 
    '''#Check the newly created file for duplicated records that have already been worked and pre-fill in comment "Not Required"
    previousFilesList = []
    previousFiles = os.listdir(path)
    for previousFile in previousFiles:
        if previousFile.endswith('.xlsx'):
            file_list.append(previousFilesList)
        else:
            pass'''
 
    # Give confirmation and let the user know the file is ready to be worked
    print(
        f'\nDone!  The merged file can be found by following this path: {path}.\n')
    input('\nPress enter for an important concluding message.  ')
    print('\nNOTE:  IMPORTANT!! Be sure to delete the .CSV files you imported into this merged file. ')
 
    print('\nHave a great day! Thanks for all you do!\n')
 
    input('\nPress enter to exit the program:')
    exit()
 
# Start the Program
while True:
    termcode = input('\nWelcome! Enter the needed term code:  ')
    nextdir2 = input(
        '\nEnter the month of the folder in which you want the merged file to be saved, (usually the current month):  ').capitalize()
    path = os.getcwd()
    print(f'\nThe path is {path}')
    input('\nPress enter to continue:')
    path = os.path.join(path, termcode, nextdir2)
    file_list = []
    files = os.listdir(path)
    for file in files:
        if file.endswith('.csv'):
            file_list.append(file)
        else:
            pass
    print(f'\nThe files have been imported into this program, next I will convert the files into a single Excel File from CSV.')
    input('\nPress enter to continue: ')
    createMergedMultipleCampsFile(file_list, termcode, nextdir2)
