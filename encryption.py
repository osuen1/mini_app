import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class DataEncryptor:
    def __init__(self, password: str):
        """
        Инициализация шифровальщика
        
        Args:
            password: Пароль для генерации ключа шифрования
        """
        self.password = password.encode()
        self.salt = b'business_trips_salt_2024'  # Можно вынести в env переменные
        self._setup_fernet()
    
    def _setup_fernet(self):
        """Настройка Fernet с ключом из пароля"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.password))
        self.fernet = Fernet(key)
    
    def encrypt_data(self, data: str) -> str:
        """
        Шифрует данные
        
        Args:
            data: Строка для шифрования
            
        Returns:
            Зашифрованная строка в base64
        """
        if data is None or data == "":
            return None
        encrypted = self.fernet.encrypt(data.encode())
        return base64.urlsafe_b64encode(encrypted).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """
        Дешифрует данные
        
        Args:
            encrypted_data: Зашифрованная строка в base64
            
        Returns:
            Расшифрованная строка
        """
        if encrypted_data is None or encrypted_data == "":
            return None
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted = self.fernet.decrypt(encrypted_bytes)
            return decrypted.decode()
        except Exception as e:
            print(f"Ошибка дешифровки: {e}")
            return None

# Глобальный экземпляр шифровальщика
encryptor = DataEncryptor("business_trips_encryption_key_2024!")

def encrypt_field(data: str) -> str:
    """
    Шифрует поле данных
    
    Args:
        data: Данные для шифрования
        
    Returns:
        Зашифрованные данные или None
    """
    return encryptor.encrypt_data(str(data)) if data is not None else None

def decrypt_field(encrypted_data: str) -> str:
    """
    Дешифрует поле данных
    
    Args:
        encrypted_data: Зашифрованные данные
        
    Returns:
        Расшифрованные данные или исходные данные если не удалось дешифровать
    """
    if encrypted_data is None:
        return None
    
    decrypted = encryptor.decrypt_data(str(encrypted_data))
    return decrypted if decrypted is not None else str(encrypted_data)