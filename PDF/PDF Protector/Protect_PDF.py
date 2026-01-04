import PyPDF2
import sys

def protect_pdf(input_pdf_path, output_pdf_path, password):
    try:
        with open(input_pdf_path, 'rb') as input_file:
            reader = PyPDF2.PdfReader(input_file)
            writer = PyPDF2.PdfWriter()

            for page_num in range(len(reader.pages)):
                writer.add_page(reader.pages[page_num])

            writer.encrypt(password)

            with open (output_pdf_path, 'wb') as output_file:
                writer.write(output_file)

            print(f"PDF Protected Succesfully. Saved as {output_pdf_path}")

    except FileNotFoundError:
        print('Error : The specified input PDF file was not found.')
    except PyPDF2.utils.pdfReadErrors:
        print('Error : The input file is not a valid PDF.')
    except Exception as e:
        print(f'An Unexpected Error Occurred: {e}')

def main():
    if len(sys.argv) != 4:
        print('Usage: Python Protect_PDF.py <input_pdf_path> <output_pdf_path> <password> ')        
        sys,exit(1) 

    input_pdf_path = sys.argv[1]
    output_pdf_path = sys.argv[2] 
    password = sys.argv[3]

    protect_pdf(input_pdf_path, output_pdf_path, password)

if __name__ == '__main__':
    main() 


