import hashlib

password = "mypassword"  # همون رمزی که وارد کردی
hashed = hashlib.sha256(password.encode()).hexdigest()
print(hashed)
