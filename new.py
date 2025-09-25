import bcrypt

# Генерация хеша пароля
password = "1234567891"
hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
print(hashed.decode('utf-8'))