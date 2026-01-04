import itertools
import string
import pikepdf
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
from tqdm import tqdm

def generate_passwords(chars, min_length, max_length):
    for length in range(min_length, max_length + 1):
        for password in itertools.product(chars, repeat=length):
            yield ''.join(password)

def load_password(wordlist_file):
    with open(wordlist_file, 'r') as f:
        for line in f:
            yield line.strip()

def try_password(pdf_file,password):
    try:
        with pikepdf.open(pdf_file, password=password)as pdf:
            print(f"\n[+] Password found: {password}")
            return password
    except pikepdf._core.PasswordError: 
        return None

def decrypt_pdf(pdf_file, password, total_passwords, max_workers=4):
    with tqdm(total=total_passwords, desc="decrypting pdf", unit="passwords")as pbar:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_password = {executor.submit(try_password, pdf_file, pwd): pwd for pwd in password}
            for future in tqdm(future_to_password,total=total_passwords):
                password= future_to_password[future]
                if future.result():
                    return future.result()
                pbar.update(1)
    print("unable to decrpyt the pdf. password not found.")
    return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='PDF Password Cracker')
    parser.add_argument('pdf_file', help='Path to the password-protected PDF file')
    parser.add_argument('-w', '--wordlist', help='Path to the wordlist file', default=None)
    parser.add_argument('-g', '--generate',action='store_true', help='Generate passwords instead of using a wordlist')
    parser.add_argument('--min-length', type=int, help='Minimum password length for generation', default=1)
    parser.add_argument('--max-length', type=int, help='Maximum password length for generation', default=4)
    parser.add_argument('-c', '--charset', type=str, help='Characters to use for password generation', default=string.ascii_letters+string.digits+string.punctuation)
    parser.add_argument('--max-workers', type=int, help='Maximum number of worker threads', default=4)
    args = parser.parse_args()

    if args.generate:
        password = generate_passwords(args.charset, args.min_length, args.max_length)
        total_passwords = sum(1 for _ in generate_passwords(args.charset, args.min_length, args.max_length))

    elif args.wordlist:
        password = load_password(args.wordlist)
        total_passwords = sum(1 for _ in load_password(args.wordlist))

    else:
        print('either --wordlist or --generate must be specified.')
        exit(1)

    decrypted_password = decrypt_pdf(args.pdf_file, password, total_passwords, args.max_workers)

    if decrypted_password:
        print(f"The PDF decrypted Succesfully: {decrypted_password}")   

    else:
        print("Failed to decrypt the PDF.")             
