import os
import pandas as pd
import fitz
import copy
import time
import zipfile
import concurrent.futures
import sys
import shutil

zip_path = sys.argv[1]
def unzip_pdf_files(zip_path, output_folder):
    with zipfile.ZipFile(zip_path, 'r') as zip_file:
        zip_file.extractall(output_folder, members=(f for f in zip_file.namelist() if f.lower().endswith('.pdf')))


def gen_dataframe(f):
    start = round(time.time(), 2)
    print(f + " start")
    temp_out = []
    doc = fitz.Document(f)
    for k, page in enumerate(doc):
        k += 1
        if k < 1:
            continue
        blocks = page.get_text("dict")["blocks"]
        for b in blocks:
            if b['type'] == 0:  # block contains text
                for l in b["lines"]:  # iterate through the text lines
                    temp_dict = copy.deepcopy(l).pop('spans')
                    temp_df = pd.DataFrame(temp_dict)
                    temp_df['page'] = k
                    temp_out += [temp_df]
    if len(temp_out) == 0:
        out_df = pd.DataFrame([], columns=['size', 'flags', 'font', 'color', 'ascender', 'descender', 'text', 'origin', 'bbox', 'page'])
    else:
        out_df = pd.concat(temp_out).reset_index(drop=True)
    out_df['filename'] = os.path.basename(f)  # Add filename column
    end = round(time.time(), 2)
    print(f + " processing time: ", end - start)
    temp_folder = f.split("\\")[-1].split(".")[0]
    #os.mkdir(r"C:\Users\chahn\Documents\temp_pdf")
    out_df.to_parquet(os.path.join(r"C:\Users\chahn\Documents\temp_pdf",temp_folder+".parquet"))

def process_archive_file(zip_path):
    topath = r"C:\Users\chahn\Documents\temp_pdf"
    #output_folder = os.path.join(topath, os.path.splitext(zip_path)[0])
    output_folder = os.path.join(topath, "temp")
    # Skip processing if the output folder already exists
    if os.path.exists(output_folder):
        print(f"Skipping {zip_path} - Output folder already exists.")
        shutil.rmtree(output_folder)

    os.makedirs(output_folder, exist_ok=True)
    unzip_pdf_files(zip_path, output_folder)

    pdf_files = [os.path.join(output_folder, f) for f in os.listdir(output_folder) if f.lower().endswith('.pdf')]
    
    with concurrent.futures.ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        futures = {executor.submit(gen_dataframe, pdf_file): pdf_file for pdf_file in pdf_files}

# Example usage:
#archive_file = "my_archive.zip"
#temp_file = process_archive_file(os.path.join(r"G:\PM\2009\06","PM.2009.06.15.Doc.zip"))


if __name__ == '__main__':
    start_all = time.time()
    process_archive_file(zip_path)
    print(start_all)
