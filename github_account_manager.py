#!/usr/bin/env python3
"""
GitHub Account Manager - Script para gestionar múltiples cuentas de GitHub
Permite detectar automáticamente a qué cuenta pertenece cada repositorio
y configurar el usuario y email de git para hacer commits con la cuenta correcta.
"""

import json
import os
import subprocess
import sys
import webbrowser
import time
from pathlib import Path
from typing import Dict, Optional, List
import getpass


class GitHubAccountManager:
    def __init__(self, config_file: str = "github_accounts.json", repo_mapping_file: str = "repo_account_mapping.json"):
        self.config_file = Path(config_file)
        self.repo_mapping_file = Path(repo_mapping_file)
        self.accounts = self.load_accounts()
        self.repo_mappings = self.load_repo_mappings()
        
    def load_accounts(self) -> Dict[str, Dict[str, str]]:
        """Cargar cuentas desde el archivo de configuración"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error cargando configuración: {e}")
                return {}
        return {}
    
    def load_repo_mappings(self) -> Dict[str, str]:
        """Cargar mapeo de repositorios a cuentas"""
        if self.repo_mapping_file.exists():
            try:
                with open(self.repo_mapping_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error cargando mapeo de repositorios: {e}")
                return {}
        return {}
    
    def save_accounts(self) -> bool:
        """Guardar cuentas en el archivo de configuración"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.accounts, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error guardando configuración: {e}")
            return False
    
    def save_repo_mappings(self) -> bool:
        """Guardar mapeo de repositorios a cuentas"""
        try:
            with open(self.repo_mapping_file, 'w', encoding='utf-8') as f:
                json.dump(self.repo_mappings, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error guardando mapeo de repositorios: {e}")
            return False
    
    def get_repo_unique_id(self, repo_path: str = ".") -> Optional[str]:
        """Obtener un ID único para el repositorio"""
        try:
            git_dir_result = subprocess.run(
                ["git", "rev-parse", "--git-dir"],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if git_dir_result.returncode != 0:
                return None
            
            git_dir = Path(git_dir_result.stdout.strip()).resolve()
            return str(git_dir)
            
        except Exception:
            return None
    
    def save_repo_mapping(self, repo_path: str = ".", account_name: str = "") -> bool:
        """Guardar la asociación entre repositorio y cuenta"""
        repo_id = self.get_repo_unique_id(repo_path)
        if not repo_id:
            return False
        
        self.repo_mappings[repo_id] = account_name
        return self.save_repo_mappings()
    
    def get_repo_account_mapping(self, repo_path: str = ".") -> Optional[str]:
        """Obtener la cuenta asociada a un repositorio"""
        repo_id = self.get_repo_unique_id(repo_path)
        if not repo_id:
            return None
        
        return self.repo_mappings.get(repo_id)
    
    def clear_repo_mapping(self, repo_path: str = ".") -> bool:
        """Limpiar la asociación de un repositorio"""
        repo_id = self.get_repo_unique_id(repo_path)
        if not repo_id or repo_id not in self.repo_mappings:
            return False
        
        del self.repo_mappings[repo_id]
        return self.save_repo_mappings()
    
    def check_github_auth_status(self) -> Dict[str, any]:
        """Verificar el estado de autenticación en GitHub"""
        status = {
            "authenticated": False,
            "username": "",
            "email": "",
            "name": "",
            "method": "",
            "error": ""
        }
        
        gh_path = r"C:\Program Files\GitHub CLI\gh.exe"
        
        # Intentar con GitHub CLI primero
        try:
            result = subprocess.run(
                f'"{gh_path}" auth status',
                capture_output=True,
                text=True,
                timeout=10,
                shell=True
            )
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if "Logged in to" in line or "Logged in to github.com account" in line:
                        status["authenticated"] = True
                        status["method"] = "GitHub CLI"
                        if "account" in line:
                            parts = line.split("account ")
                            if len(parts) > 1:
                                username = parts[1].split(" ")[0]
                                status["username"] = username
                        elif "as" in line and "github.com" in line:
                            username = line.split("as ")[1].split(" ")[0]
                            status["username"] = username
                
                # Obtener información del usuario
                if status["username"]:
                    user_result = subprocess.run(
                        f'"{gh_path}" api user',
                        capture_output=True,
                        text=True,
                        timeout=10,
                        shell=True
                    )
                    
                    if user_result.returncode == 0:
                        user_data = json.loads(user_result.stdout)
                        status["email"] = user_data.get("email", "")
                        status["name"] = user_data.get("name", "")
                
                return status
                
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, json.JSONDecodeError, FileNotFoundError) as e:
            status["error"] = f"Error usando GitHub CLI: {str(e)}"
        
        return status
    
    def find_existing_account_by_username(self, username: str) -> Optional[str]:
        """Buscar si ya existe una cuenta con el username dado"""
        for account_name, account_data in self.accounts.items():
            if account_data["username"].lower() == username.lower():
                return account_name
        return None
    
    def generate_unique_account_name(self, base_name: str) -> str:
        """Generar un nombre único para la cuenta"""
        # Limpiar el nombre base
        base_name = base_name.lower().replace(" ", "_").replace("-", "_")
        
        # Si el nombre base no existe, usarlo
        if base_name not in self.accounts:
            return base_name
        
        # Generar variante con número
        counter = 2
        while f"{base_name}_{counter}" in self.accounts:
            counter += 1
        
        return f"{base_name}_{counter}"
    
    def add_account_simple_browser(self) -> bool:
        """Agregar cuenta de forma simple usando solo el navegador"""
        print("\n🔧 Agregar cuenta (método simple)")
        print("=" * 50)
        
        print("\n🌐 Abriendo GitHub en tu navegador...")
        webbrowser.open("https://github.com/login")
        
        print("\n📋 Instrucciones:")
        print("   1. Inicia sesión en GitHub con la cuenta que deseas agregar")
        print("   2. Una vez que hayas iniciado sesión, vuelve aquí")
        print("   3. El script detectará automáticamente tu cuenta")
        
        input("\n✅ Presiona Enter cuando hayas iniciado sesión...")
        
        # Intentar detectar la cuenta
        print("\n🔍 Detectando cuenta...")
        account_data = self.detect_logged_in_account()
        
        if account_data and account_data.get("username"):
            return self._process_detected_account(account_data)
        else:
            print("\n❌ No se pudo detectar la cuenta automáticamente")
            print("💡 Opciones:")
            print("   1. Asegúrate de haber iniciado sesión en GitHub")
            print("   2. Intenta cerrar y reabrir el navegador")
            print("   3. Usa la opción 2 del menú para agregar la cuenta manualmente")
            return False
    
    def detect_logged_in_account(self) -> Optional[Dict[str, str]]:
        """Detectar cuenta logueada usando GitHub CLI"""
        gh_path = r"C:\Program Files\GitHub CLI\gh.exe"
        
        try:
            # Intentar con gh auth status
            result = subprocess.run(
                f'"{gh_path}" auth status',
                capture_output=True,
                text=True,
                timeout=10,
                shell=True
            )
            
            if result.returncode == 0:
                # Parsear username
                lines = result.stdout.strip().split('\n')
                username = ""
                
                for line in lines:
                    if "account" in line.lower():
                        parts = line.split("account ")
                        if len(parts) > 1:
                            username = parts[1].split(" ")[0].strip()
                            break
                    elif " as " in line and "github.com" in line:
                        username = line.split(" as ")[1].split(" ")[0].strip()
                        break
                
                if username:
                    # Intentar obtener más información
                    user_result = subprocess.run(
                        f'"{gh_path}" api user',
                        capture_output=True,
                        text=True,
                        timeout=10,
                        shell=True
                    )
                    
                    email = ""
                    name = ""
                    
                    if user_result.returncode == 0:
                        try:
                            user_data = json.loads(user_result.stdout)
                            email = user_data.get("email", "")
                            name = user_data.get("name", "")
                        except:
                            pass
                    
                    return {
                        "username": username,
                        "email": email or f"{username}@users.noreply.github.com",
                        "name": name
                    }
        except:
            pass
        
        return None
    
    def add_account_auto_detect(self) -> bool:
        """Agregar cuenta con detección automática desde GitHub"""
        print("\n🔧 Agregar cuenta con detección automática")
        print("=" * 50)
        
        gh_path = r"C:\Program Files\GitHub CLI\gh.exe"
        
        # Verificar si GitHub CLI está disponible
        try:
            test_result = subprocess.run(
                f'"{gh_path}" --version',
                capture_output=True,
                timeout=5,
                shell=True
            )
            gh_available = test_result.returncode == 0
        except:
            gh_available = False
        
        if not gh_available:
            print("⚠️  GitHub CLI no está disponible")
            print("💡 Usando método alternativo con navegador...")
            return self.add_account_simple_browser()
        
        # Verificar si ya hay una sesión activa
        print("🔍 Verificando sesión actual de GitHub...")
        current_status = self.check_github_auth_status()
        
        if current_status["authenticated"]:
            print(f"✅ Ya hay una sesión activa:")
            print(f"   Usuario: {current_status['username']}")
            print(f"   Método: {current_status['method']}")
            
            # Verificar si esta cuenta ya existe
            existing_account = self.find_existing_account_by_username(current_status["username"])
            
            if existing_account:
                print(f"\n⚠️  Esta cuenta ya está registrada como '{existing_account}'")
                print("\nOpciones:")
                print("1. 🔄 Usar cuenta existente (no hacer nada)")
                print("2. 🆕 Autorizar otra cuenta diferente")
                print("3. 📝 Crear nuevo alias para esta misma cuenta")
                print("4. 🔙 Volver al menú")
                
                choice = input("\nSelecciona una opción (1-4): ").strip()
                
                if choice == "1":
                    print(f"✅ Usando cuenta existente '{existing_account}'")
                    return True
                elif choice == "2":
                    print("\n🔄 Para agregar otra cuenta:")
                    print("   1. Cierra sesión en GitHub en tu navegador")
                    print("   2. Opcionalmente ejecuta: gh auth logout")
                    print("   3. Vuelve a intentar")
                    return False
                elif choice == "3":
                    return self._create_account_alias(current_status)
                else:
                    return False
            else:
                # Cuenta detectada pero no registrada
                print("\n¿Deseas registrar esta cuenta? (s/n): ", end="")
                if input().strip().lower() == 's':
                    return self._process_detected_account(current_status)
                else:
                    return False
        
        # No hay sesión activa - usar método simple con navegador
        print("\n❌ No hay sesión activa detectada")
        print("💡 Usando método simple con navegador...")
        return self.add_account_simple_browser()
    
    def _create_account_alias(self, account_data: Dict) -> bool:
        """Crear un nuevo alias para una cuenta existente"""
        username = account_data["username"]
        email = account_data.get("email") or f"{username}@users.noreply.github.com"
        name = account_data.get("name", "")
        
        print(f"\n📝 Crear nuevo alias para @{username}")
        print("=" * 50)
        
        suggested_name = self.generate_unique_account_name(name or username)
        print(f"Nombre sugerido: {suggested_name}")
        
        custom_name = input("Ingresa un nombre personalizado (Enter para usar sugerido): ").strip()
        
        if custom_name:
            final_name = self.generate_unique_account_name(custom_name)
        else:
            final_name = suggested_name
        
        # Intentar obtener token
        token = self._try_get_token()
        
        print(f"\n✅ Creando alias '{final_name}' para @{username}")
        return self.add_account(final_name, username, email, token)
    
    def _process_detected_account(self, account_data: Dict) -> bool:
        """Procesar una cuenta detectada y registrarla"""
        username = account_data["username"]
        email = account_data.get("email") or f"{username}@users.noreply.github.com"
        name = account_data.get("name", "")
        
        print(f"\n✅ Cuenta detectada:")
        print(f"   Username: {username}")
        if name:
            print(f"   Nombre: {name}")
        print(f"   Email: {email}")
        
        # Verificar si ya existe
        existing_account = self.find_existing_account_by_username(username)
        
        if existing_account:
            print(f"\n⚠️  Esta cuenta ya existe como '{existing_account}'")
            print("\n¿Deseas crear un alias adicional? (s/n): ", end="")
            
            if input().strip().lower() == 's':
                return self._create_account_alias(account_data)
            else:
                print(f"✅ Usando cuenta existente '{existing_account}'")
                return True
        
        # Crear nueva cuenta
        account_name = self.generate_unique_account_name(name or username)
        
        print(f"\n📋 Se creará la cuenta con el nombre: {account_name}")
        custom = input("¿Deseas usar un nombre diferente? (Enter para continuar, o escribe el nombre): ").strip()
        
        if custom:
            account_name = self.generate_unique_account_name(custom)
        
        # Intentar obtener token
        token = self._try_get_token()
        
        print(f"\n✅ Registrando cuenta '{account_name}'...")
        return self.add_account(account_name, username, email, token)
    
    def _try_get_token(self) -> str:
        """Intentar obtener el token de GitHub CLI"""
        try:
            gh_path = r"C:\Program Files\GitHub CLI\gh.exe"
            token_result = subprocess.run(
                f'"{gh_path}" auth token',
                capture_output=True,
                text=True,
                timeout=10,
                shell=True
            )
            if token_result.returncode == 0:
                token = token_result.stdout.strip()
                if token:
                    print("   ✓ Token obtenido automáticamente")
                    return token
        except:
            pass
        
        print("   ⚠️  No se pudo obtener token automáticamente")
        return ""
    
    def add_account(self, name: str, username: str, email: str, token: str = "") -> bool:
        """Agregar una nueva cuenta de GitHub"""
        if name in self.accounts:
            print(f"❌ La cuenta '{name}' ya existe. Usa otro nombre.")
            return False
        
        self.accounts[name] = {
            "username": username,
            "email": email,
            "token": token
        }
        
        if self.save_accounts():
            print(f"✓ Cuenta '{name}' agregada correctamente.")
            return True
        return False
    
    def add_account_interactive(self) -> bool:
        """Agregar una nueva cuenta de GitHub de forma interactiva"""
        print("\n🔧 Agregar nueva cuenta de GitHub")
        print("=" * 40)
        
        # Solicitar username primero para verificar duplicados
        while True:
            username = input("Username de GitHub: ").strip()
            if not username:
                print("❌ El username no puede estar vacío.")
                continue
            
            # Verificar si ya existe
            existing = self.find_existing_account_by_username(username)
            if existing:
                print(f"⚠️  Ya existe una cuenta con username '{username}' (nombre: '{existing}')")
                print("¿Deseas crear un alias adicional para esta cuenta? (s/n): ", end="")
                if input().strip().lower() != 's':
                    return False
            break
        
        # Solicitar nombre descriptivo
        while True:
            suggested_name = self.generate_unique_account_name(username)
            print(f"\nNombre sugerido: {suggested_name}")
            name = input("Nombre para la cuenta (Enter para usar sugerido): ").strip()
            
            if not name:
                name = suggested_name
            else:
                name = self.generate_unique_account_name(name)
            
            break
        
        # Solicitar email
        while True:
            default_email = f"{username}@users.noreply.github.com"
            print(f"\nEmail sugerido: {default_email}")
            email = input("Email de GitHub (Enter para usar sugerido): ").strip()
            
            if not email:
                email = default_email
            elif "@" not in email or "." not in email.split("@")[1]:
                print("❌ El email no parece válido.")
                continue
            break
        
        # Solicitar token (opcional)
        print("\n📝 Token de GitHub (opcional):")
        print("   Genera uno en: https://github.com/settings/tokens")
        token = getpass.getpass("Token (Enter para omitir): ").strip()
        
        # Confirmar datos
        print("\n📋 Resumen:")
        print(f"  Nombre: {name}")
        print(f"  Username: {username}")
        print(f"  Email: {email}")
        print(f"  Token: {'✓ Configurado' if token else '❌ No configurado'}")
        
        confirm = input("\n¿Confirmar? (s/n): ").strip().lower()
        if confirm != 's':
            print("❌ Cancelado.")
            return False
        
        return self.add_account(name, username, email, token)
    
    def list_accounts(self) -> None:
        """Listar todas las cuentas configuradas"""
        if not self.accounts:
            print("\n📭 No hay cuentas configuradas.")
            return
        
        print("\n📋 Cuentas configuradas:")
        print("=" * 60)
        
        for name, account in self.accounts.items():
            print(f"\n🔹 {name}")
            print(f"   Username: @{account['username']}")
            print(f"   Email: {account['email']}")
            print(f"   Token: {'✓ Configurado' if account.get('token') else '❌ No configurado'}")
    
    def get_repo_info(self, repo_path: str = ".") -> Optional[Dict[str, str]]:
        """Obtener información del repositorio actual"""
        try:
            result = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print("No se pudo obtener la URL del repositorio remoto.")
                return None
            
            remote_url = result.stdout.strip()
            
            if "github.com" in remote_url:
                if remote_url.startswith("git@"):
                    username = remote_url.split(":")[1].split("/")[0]
                else:
                    username = remote_url.split("github.com/")[1].split("/")[0]
                
                return {
                    "username": username,
                    "remote_url": remote_url
                }
            
            print("El repositorio no parece ser de GitHub.")
            return None
            
        except Exception as e:
            print(f"Error obteniendo información del repositorio: {e}")
            return None
    
    def detect_account(self, repo_path: str = ".") -> Optional[str]:
        """Detectar qué cuenta corresponde al repositorio actual"""
        repo_info = self.get_repo_info(repo_path)
        if not repo_info:
            return None
        
        repo_username = repo_info["username"]
        
        for account_name, account_data in self.accounts.items():
            if account_data["username"].lower() == repo_username.lower():
                return account_name
        
        print(f"No se encontró una cuenta configurada para el usuario '{repo_username}'.")
        return None
    
    def switch_account(self, account_name: str, repo_path: str = ".") -> bool:
        """Cambiar la configuración de git para usar la cuenta especificada"""
        if account_name not in self.accounts:
            print(f"La cuenta '{account_name}' no existe.")
            return False
        
        account = self.accounts[account_name]
        
        try:
            subprocess.run(
                ["git", "config", "user.name", account["username"]],
                cwd=repo_path,
                check=True
            )
            
            subprocess.run(
                ["git", "config", "user.email", account["email"]],
                cwd=repo_path,
                check=True
            )
            
            print(f"✓ Configuración cambiada a la cuenta '{account_name}'")
            print(f"  Usuario: {account['username']}")
            print(f"  Email: {account['email']}")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"Error cambiando la configuración de git: {e}")
            return False
    
    def switch_account_interactive(self) -> bool:
        """Cambiar la configuración de git de forma interactiva"""
        if not self.accounts:
            print("❌ No hay cuentas configuradas. Usa 'add' primero.")
            return False
        
        print("\n🔄 Seleccionar cuenta:")
        print("=" * 40)
        
        account_list = list(self.accounts.keys())
        for i, name in enumerate(account_list, 1):
            account = self.accounts[name]
            print(f"{i}. {name} (@{account['username']})")
        
        while True:
            try:
                choice = input(f"\nSelecciona (1-{len(account_list)}): ").strip()
                if not choice:
                    print("❌ Debes seleccionar una cuenta.")
                    continue
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(account_list):
                    selected_account = account_list[choice_num - 1]
                    return self.switch_account(selected_account)
                else:
                    print(f"❌ Elige entre 1 y {len(account_list)}.")
            except ValueError:
                print("❌ Ingresa un número válido.")
    
    def auto_switch(self, repo_path: str = ".") -> bool:
        """Detectar y cambiar a la cuenta correcta automáticamente"""
        print("🔍 Verificando configuración del repositorio...")
        
        mapped_account = self.get_repo_account_mapping(repo_path)
        if mapped_account:
            print(f"✓ Repositorio configurado para '{mapped_account}'")
            return self.switch_account(mapped_account, repo_path)
        
        print("🔍 Detectando cuenta...")
        account_name = self.detect_account(repo_path)
        
        if account_name:
            if self.save_repo_mapping(repo_path, account_name):
                print(f"✓ Asociación guardada: repositorio -> '{account_name}'")
            return self.switch_account(account_name, repo_path)
        else:
            print("No se pudo detectar la cuenta automáticamente.")
            print("Usa 'list' para ver cuentas y 'switch' para cambiar manualmente.")
            return False
    
    def get_current_config(self, repo_path: str = ".") -> None:
        """Mostrar la configuración actual de git"""
        try:
            name_result = subprocess.run(
                ["git", "config", "user.name"],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            email_result = subprocess.run(
                ["git", "config", "user.email"],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            print("\n⚙️  Configuración actual de git:")
            print(f"  Usuario: {name_result.stdout.strip()}")
            print(f"  Email: {email_result.stdout.strip()}")
            
        except subprocess.CalledProcessError:
            print("No se pudo obtener la configuración actual de git.")


def show_menu():
    """Mostrar el menú principal"""
    print("\n" + "="*50)
    print("🚀 GitHub Account Manager - Menú Principal")
    print("="*50)
    print("1. 🌐 Agregar cuenta con detección automática")
    print("2. 📝 Agregar cuenta manualmente")
    print("3. 📋 Listar cuentas configuradas")
    print("4. 🔍 Detectar cuenta del repositorio actual")
    print("5. 🔄 Cambiar cuenta manualmente")
    print("6. ⚡ Detección y cambio automático")
    print("7. 🗑️  Limpiar asociación del repositorio")
    print("8. ⚙️  Ver configuración actual de git")
    print("9. ❓ Ayuda")
    print("10. 🚪 Salir")
    print("="*50)


def main():
    """Función principal del script"""
    manager = GitHubAccountManager()
    
    # Modo CLI
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "add":
            if len(sys.argv) >= 5:
                name = sys.argv[2]
                username = sys.argv[3]
                email = sys.argv[4]
                token = sys.argv[5] if len(sys.argv) > 5 else ""
                manager.add_account(name, username, email, token)
            else:
                print("Uso: add <nombre> <username> <email> [token]")
        elif command == "add-auto":
            manager.add_account_auto_detect()
        elif command == "list":
            manager.list_accounts()
        elif command == "detect":
            repo_info = manager.get_repo_info()
            if repo_info:
                print(f"\n📁 Información del repositorio:")
                print(f"  Username: {repo_info['username']}")
                print(f"  URL: {repo_info['remote_url']}")
                account_name = manager.detect_account()
                if account_name:
                    print(f"  Cuenta detectada: {account_name}")
        elif command == "switch":
            if len(sys.argv) >= 3:
                account_name = sys.argv[2]
                manager.switch_account(account_name)
            else:
                manager.switch_account_interactive()
        elif command == "auto":
            manager.auto_switch()
        elif command == "clear":
            if manager.clear_repo_mapping():
                print("✓ Asociación eliminada.")
            else:
                print("❌ No se pudo eliminar la asociación.")
        elif command == "current":
            manager.get_current_config()
        elif command == "help":
            print("GitHub Account Manager - Ayuda")
            print("\nGestiona múltiples cuentas de GitHub fácilmente.")
            print("\nModo interactivo: python github_account_manager.py")
            print("Modo CLI: python github_account_manager.py <comando>")
        else:
            print(f"Comando desconocido: {command}")
            print("Usa 'help' para ver comandos disponibles.")
        return
    
    # Modo interactivo
    while True:
        show_menu()
        
        try:
            choice = input("\nSelecciona una opción (1-10): ").strip()
            
            if choice == "1":
                manager.add_account_auto_detect()
            
            elif choice == "2":
                manager.add_account_interactive()
            
            elif choice == "3":
                manager.list_accounts()
            
            elif choice == "4":
                repo_info = manager.get_repo_info()
                if repo_info:
                    print(f"\n📁 Información del repositorio:")
                    print(f"  Username: {repo_info['username']}")
                    print(f"  URL: {repo_info['remote_url']}")
                    account_name = manager.detect_account()
                    if account_name:
                        print(f"  Cuenta detectada: {account_name}")
            
            elif choice == "5":
                manager.switch_account_interactive()
            
            elif choice == "6":
                manager.auto_switch()
            
            elif choice == "7":
                mapped_account = manager.get_repo_account_mapping()
                if mapped_account:
                    print(f"\n📁 Repositorio asociado a: {mapped_account}")
                    confirm = input("¿Eliminar asociación? (s/n): ").strip().lower()
                    if confirm == 's':
                        if manager.clear_repo_mapping():
                            print("✓ Asociación eliminada.")
                        else:
                            print("❌ Error al eliminar.")
                else:
                    print("\n📁 Sin asociación guardada.")
            
            elif choice == "8":
                manager.get_current_config()
            
            elif choice == "9":
                print("\n❓ Ayuda - GitHub Account Manager")
                print("="*40)
                print("Gestiona múltiples cuentas de GitHub y configura")
                print("automáticamente la cuenta correcta por repositorio.\n")
                print("🔧 Características:")
                print("• Agregar múltiples cuentas")
                print("• Detección automática por repositorio")
                print("• Prevención de duplicados")
                print("• Cambio automático de configuración\n")
            
            elif choice == "10":
                print("\n👋 ¡Hasta luego!")
                break
            
            else:
                print("❌ Opción no válida. Selecciona 1-10.")
        
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
        
        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    main()