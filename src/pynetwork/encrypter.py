import math

encrypter_number = 0
decrypter_number = 0

def encrypt_code(code: str):
    #Encryptes the code with a numbet that is set by a person themselves
    
    #To keep this number safe the program always adds 1
    encrypter_number += 1
    return code*encrypter_number

def decrypt_code(code: str):
    #Decryptes the code
    decrypter_number += 1
    return code / decrypter_number

