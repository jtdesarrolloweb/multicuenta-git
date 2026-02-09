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
            # Obtener el directorio .git para identificar el repositorio de forma única
            git_dir_result = subprocess.run(
                ["git", "rev-parse", "--git-dir"],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if git_dir_result.returncode != 0:
                return None
            
            git_dir = Path(git_dir_result.strip()).resolve()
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
    
    def save_accounts(self) -> bool:
        """Guardar cuentas en el archivo de configuración"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.accounts, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error guardando configuración: {e}")
            return False
    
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
        
        # Ruta completa de GitHub CLI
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
                # Parsear la salida de gh auth status
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if "Logged in to" in line or "Logged in to github.com account" in line:
                        status["authenticated"] = True
                        status["method"] = "GitHub CLI"
                        # Extraer username de la línea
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
                        ["&", gh_path, "api", "user"],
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
                
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, json.JSONDecodeError, FileNotFoundError):
            status["error"] = f"Error usando GitHub CLI: {str(e)}"
        
        # Intentar con curl a la API
        try:
            result = subprocess.run(
                ["curl", "-s", "-I", "https://api.github.com/user"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0 and "200 OK" in result.stdout:
                # Intentar obtener datos del usuario
                user_result = subprocess.run(
                    ["curl", "-s", "https://api.github.com/user"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if user_result.returncode == 0:
                    user_data = json.loads(user_result.stdout)
                    if "login" in user_data:
                        status["authenticated"] = True
                        status["method"] = "API Pública"
                        status["username"] = user_data.get("login", "")
                        status["email"] = user_data.get("email", "")
                        status["name"] = user_data.get("name", "")
            
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, json.JSONDecodeError, FileNotFoundError):
            if status["error"]:
                status["error"] += f"\nError usando API: {str(e)}"
            else:
                status["error"] = f"Error usando API: {str(e)}"
        
        return status
    
    def switch_github_account(self) -> bool:
        """Permitir cambiar de cuenta en GitHub"""
        print("\n🔄 Cambiar de cuenta en GitHub")
        print("=" * 40)
        
        # Ruta completa de GitHub CLI
        gh_path = r"C:\Program Files\GitHub CLI\gh.exe"
        
        # Verificar estado actual
        current_status = self.check_github_auth_status()
        
        if current_status["authenticated"]:
            print(f"✅ Sesión actual detectada:")
            print(f"   Usuario: {current_status['username']}")
            print(f"   Método: {current_status['method']}")
            if current_status["email"]:
                print(f"   Email: {current_status['email']}")
            
            print("\nOpciones disponibles:")
            print("1. 🌐 Abrir GitHub para cambiar de cuenta")
            print("2. 📝 Usar GitHub CLI para cambiar de cuenta")
            print("3. 🔙 Volver al menú principal")
            
            choice = input("\nSelecciona una opción (1-3): ").strip()
            
            if choice == "1":
                print("\n🌐 Abriendo GitHub en tu navegador...")
                print("Por favor:")
                print("1. Haz clic en tu perfil en la esquina superior derecha")
                print("2. Selecciona 'Sign out' si quieres cerrar sesión")
                print("3. Inicia sesión con la cuenta deseada")
                print("4. Vuelve aquí y presiona Enter para continuar...")
                
                webbrowser.open("https://github.com")
                input("\nPresiona Enter cuando hayas cambiado de cuenta...")
                
                # Verificar nueva sesión
                new_status = self.check_github_auth_status()
                if new_status["authenticated"] and new_status["username"] != current_status["username"]:
                    print(f"\n✅ Cambio de cuenta exitoso:")
                    print(f"   Nuevo usuario: {new_status['username']}")
                    
                    # Ofrecer agregar esta cuenta
                    print("\n¿Deseas agregar esta cuenta al gestor? (s/n): ", end="")
                    if input().strip().lower() == 's':
                        return self.add_account_auto_detect()
                    return True
                else:
                    print("\n❌ No se detectó un cambio de cuenta")
                    return False
                    
            elif choice == "2":
                print("\n📝 Usando GitHub CLI para cambiar de cuenta...")
                print("Ejecuta: gh auth login")
                print("Sigue las instrucciones para cambiar de cuenta")
                
                try:
                    subprocess.run([gh_path, "auth", "login"], check=True, shell=True)
                    print("\n✅ Proceso de login completado")
                    
                    # Verificar nueva sesión
                    new_status = self.check_github_auth_status()
                    if new_status["authenticated"]:
                        print(f"✅ Sesión actualizada: {new_status['username']}")
                        
                        # Ofrecer agregar esta cuenta
                        print("\n¿Deseas agregar esta cuenta al gestor? (s/n): ", end="")
                        if input().strip().lower() == 's':
                            return self.add_account_auto_detect()
                        return True
                except subprocess.CalledProcessError:
                    print("\n❌ Error durante el proceso de login")
                    return False
                    
            elif choice == "3":
                return False
                
        else:
            print("❌ No se detectó ninguna sesión activa en GitHub")
            print("\nOpciones disponibles:")
            print("1. 🌐 Abrir GitHub para iniciar sesión")
            print("2. 📝 Usar GitHub CLI para iniciar sesión")
            print("3. 🔙 Volver al menú principal")
            
            choice = input("\nSelecciona una opción (1-3): ").strip()
            
            if choice == "1":
                print("\n🌐 Abriendo GitHub en tu navegador...")
                print("Por favor, inicia sesión con tu cuenta de GitHub")
                print("Luego presiona Enter para continuar...")
                
                webbrowser.open("https://github.com")
                input("\nPresiona Enter cuando hayas iniciado sesión...")
                
                # Verificar sesión
                new_status = self.check_github_auth_status()
                if new_status["authenticated"]:
                    print(f"\n✅ Sesión iniciada exitosamente:")
                    print(f"   Usuario: {new_status['username']}")
                    
                    # Ofrecer agregar esta cuenta
                    print("\n¿Deseas agregar esta cuenta al gestor? (s/n): ", end="")
                    if input().strip().lower() == 's':
                        return self.add_account_auto_detect()
                    return True
                else:
                    print("\n❌ No se detectó sesión iniciada")
                    return False
                    
            elif choice == "2":
                print("\n📝 Usando GitHub CLI para iniciar sesión...")
                print("Ejecuta: gh auth login")
                print("Sigue las instrucciones para iniciar sesión")
                
                try:
                    subprocess.run([gh_path, "auth", "login"], check=True, shell=True)
                    print("\n✅ Proceso de login completado")
                    
                    # Verificar sesión
                    new_status = self.check_github_auth_status()
                    if new_status["authenticated"]:
                        print(f"✅ Sesión iniciada: {new_status['username']}")
                        
                        # Ofrecer agregar esta cuenta
                        print("\n¿Deseas agregar esta cuenta al gestor? (s/n): ", end="")
                        if input().strip().lower() == 's':
                            return self.add_account_auto_detect()
                        return True
                except subprocess.CalledProcessError:
                    print("\n❌ Error durante el proceso de login")
                    return False
                    
            elif choice == "3":
                return False
        
        return False
    
    def detect_logged_in_account(self) -> Optional[Dict[str, str]]:
        """Detectar automáticamente la cuenta de GitHub logueada"""
        print("\n🌐 Verificando estado de autenticación en GitHub...")
        
        # Verificar estado actual
        status = self.check_github_auth_status()
        
        if status["authenticated"]:
            print(f"✅ Sesión detectada exitosamente:")
            print(f"   Usuario: {status['username']}")
            print(f"   Método: {status['method']}")
            if status["email"]:
                print(f"   Email: {status['email']}")
            if status["name"]:
                print(f"   Nombre: {status['name']}")
            
            return {
                "username": status["username"],
                "email": status["email"],
                "name": status["name"]
            }
        else:
            print("❌ No se detectó ninguna sesión activa")
            print("Por favor:")
            print("1. Inicia sesión en GitHub en tu navegador")
            print("2. O usa 'gh auth login' si tienes GitHub CLI instalado")
            print("\n¿Deseas abrir GitHub para iniciar sesión? (s/n): ", end="")
            
            if input().strip().lower() == 's':
                webbrowser.open("https://github.com")
                print("\nPresiona Enter cuando hayas iniciado sesión...")
                input()
                
                # Verificar nuevamente
                new_status = self.check_github_auth_status()
                if new_status["authenticated"]:
                    print(f"\n✅ Sesión iniciada exitosamente:")
                    print(f"   Usuario: {new_status['username']}")
                    
                    return {
                        "username": new_status["username"],
                        "email": new_status["email"],
                        "name": new_status["name"]
                    }
                else:
                    print("\n❌ No se pudo detectar la sesión")
                    return None
            else:
                return None
    
    def add_account_auto_detect(self) -> bool:
        """Agregar cuenta con detección automática desde GitHub"""
        print("\n🔧 Agregar cuenta con detección automática")
        print("=" * 50)
        
        # Detectar cuenta automáticamente
        account_data = self.detect_logged_in_account()
        
        if account_data and account_data["username"]:
            print(f"✅ Cuenta detectada automáticamente:")
            print(f"  Username: {account_data['username']}")
            if account_data.get("name"):
                print(f"  Nombre: {account_data['name']}")
            if account_data["email"]:
                print(f"  Email: {account_data['email']}")
            else:
                print("  Email: No detectado (deberás ingresarlo manualmente)")
            
            # Verificar si la cuenta ya existe
            existing_account = None
            for name, account in self.accounts.items():
                if account["username"].lower() == account_data["username"].lower():
                    existing_account = name
                    break
            
            if existing_account:
                print(f"\n⚠️  La cuenta '{account_data['username']}' ya existe en el gestor:")
                print(f"   Nombre guardado: {existing_account}")
                print(f"   Email guardado: {self.accounts[existing_account]['email']}")
                
                print("\nOpciones disponibles:")
                print("1. 🔄 Usar cuenta existente")
                print("2. 📝 Crear nuevo registro con diferente nombre")
                print("3. 🔙 Volver al menú principal")
                
                choice = input("\nSelecciona una opción (1-3): ").strip()
                
                if choice == "1":
                    print(f"\n✅ Usando cuenta existente '{existing_account}'")
                    return True
                    
                elif choice == "2":
                    # Usar GitHub CLI para crear nuevo registro
                    print("\n📝 Usando GitHub CLI para crear nuevo registro...")
                    print("El script te ayudará a configurar la cuenta con GitHub CLI.")
                    
                    # Obtener información actual de GitHub CLI
                    try:
                        user_result = subprocess.run(
                            [gh_path, "api", "user"],
                            capture_output=True,
                            text=True,
                            timeout=10,
                            shell=True
                        )
                        
                        if user_result.returncode == 0:
                            user_data = json.loads(user_result.stdout)
                            username = user_data.get("login", "")
                            email = user_data.get("email", "")
                            name = user_data.get("name", "")
                            
                            print(f"\n✅ Información obtenida de GitHub CLI:")
                            print(f"  Username: {username}")
                            print(f"  Nombre: {name}")
                            print(f"  Email: {email}")
                            
                            # Solicitar nombre descriptivo
                            while True:
                                new_name = input(f"\nNombre descriptivo para '{username}' (ej: personal, trabajo): ").strip()
                                if not new_name:
                                    print("❌ El nombre no puede estar vacío.")
                                    continue
                                if new_name in self.accounts:
                                    print(f"❌ El nombre '{new_name}' ya existe. Elige otro.")
                                    continue
                                break
                            
                            # Solicitar token (opcional)
                            print("\n📝 Token de GitHub (opcional pero recomendado):")
                            print("   Puedes generarlo en: https://github.com/settings/tokens")
                            token = getpass.getpass("Token (presiona Enter para omitir): ").strip()
                            
                            # Confirmar datos
                            print("\n📋 Resumen del nuevo registro:")
                            print(f"  Nombre: {new_name}")
                            print(f"  Username: {username}")
                            print(f"  Email: {email}")
                            print(f"  Token: {'✓ Configurado' if token else '❌ No configurado'}")
                            
                            confirm = input("\n¿Confirmar nuevo registro? (s/n): ").strip().lower()
                            if confirm != 's':
                                print("❌ Operación cancelada.")
                                return False
                            
                            return self.add_account(new_name, username, email, token)
                        else:
                            print("❌ Error obteniendo información de GitHub CLI")
                            return False
                            
                    except Exception as e:
                        print(f"❌ Error usando GitHub CLI: {e}")
                        return False
                    
                elif choice == "3":
                    return False
                    
            else:
                # Solicitar nombre descriptivo para nueva cuenta
                while True:
                    name = input(f"\nNombre descriptivo para '{account_data['username']}' (ej: personal, trabajo): ").strip()
                    if not name:
                        print("❌ El nombre no puede estar vacío.")
                        continue
                    if name in self.accounts:
                        print(f"❌ La cuenta '{name}' ya existe. Elige otro nombre.")
                        continue
                    break
                
                # Solicitar email si no se detectó
                email = account_data.get("email", "")
                if not email:
                    while True:
                        email = input("Email de GitHub: ").strip()
                        if not email:
                            print("❌ El email no puede estar vacío.")
                            continue
                        if "@" not in email or "." not in email.split("@")[1]:
                            print("❌ El email no parece válido.")
                            continue
                        break
                
                # Solicitar token (opcional)
                print("\n📝 Token de GitHub (opcional pero recomendado):")
                print("   Puedes generarlo en: https://github.com/settings/tokens")
                token = getpass.getpass("Token (presiona Enter para omitir): ").strip()
                
                # Confirmar datos
                print("\n📋 Resumen de la cuenta a agregar:")
                print(f"  Nombre: {name}")
                print(f"  Username: {account_data['username']}")
                print(f"  Email: {email}")
                print(f"  Token: {'✓ Configurado' if token else '❌ No configurado'}")
                
                confirm = input("\n¿Confirmar agregación? (s/n): ").strip().lower()
                if confirm != 's':
                    print("❌ Operación cancelada.")
                    return False
                
                return self.add_account(name, account_data['username'], email, token)
        
        else:
            print("❌ No se pudo detectar automáticamente la cuenta.")
            print("Abriendo navegador para que inicies sesión...")
            
            # Abrir GitHub automáticamente
            webbrowser.open("https://github.com")
            
            print("\n📝 Por favor:")
            print("1. Inicia sesión en GitHub")
            print("2. Vuelve aquí y presiona Enter para continuar...")
            input("\nPresiona Enter cuando hayas iniciado sesión...")
            
            # Intentar detectar nuevamente
            account_data = self.detect_logged_in_account()
            
            if account_data and account_data["username"]:
                print(f"\n✅ Sesión detectada:")
                print(f"   Usuario: {account_data['username']}")
                
                # Verificar si la cuenta ya existe
                existing_account = None
                for name, account in self.accounts.items():
                    if account["username"].lower() == account_data["username"].lower():
                        existing_account = name
                        break
                
                if existing_account:
                    print(f"\n⚠️  La cuenta '{account_data['username']}' ya existe:")
                    print(f"   Nombre guardado: {existing_account}")
                    print(f"   Email guardado: {self.accounts[existing_account]['email']}")
                    
                    print("\nOpciones disponibles:")
                    print("1. 🔄 Usar cuenta existente")
                    print("2. 📝 Crear nuevo registro con diferente nombre")
                    print("3. 🔙 Volver al menú principal")
                    
                    choice = input("\nSelecciona una opción (1-3): ").strip()
                    
                    if choice == "1":
                        print(f"\n✅ Usando cuenta existente '{existing_account}'")
                        return True
                        
                    elif choice == "2":
                        # Crear nuevo registro (mismo código que antes)
                        return self.add_account_auto_detect()
                        
                    elif choice == "3":
                        return False
                else:
                    # Crear nuevo registro
                    return self.add_account_auto_detect()
            else:
                print("❌ No se pudo detectar la sesión después del login.")
                print("\n¿Deseas intentar agregar la cuenta manualmente? (s/n): ", end="")
                
                if input().strip().lower() == 's':
                    return self.add_account_interactive()
                return False
    
    def add_account_interactive(self) -> bool:
        print("\n🔧 Agregar nueva cuenta de GitHub")
        print("=" * 40)
        
        # Solicitar nombre descriptivo
        while True:
            name = input("Nombre descriptivo para la cuenta (ej: personal, trabajo): ").strip()
            if not name:
                print("❌ El nombre no puede estar vacío.")
                continue
            if name in self.accounts:
                print(f"❌ La cuenta '{name}' ya existe. Elige otro nombre.")
                continue
            break
        
        # Solicitar username
        while True:
            username = input("Username de GitHub: ").strip()
            if not username:
                print("❌ El username no puede estar vacío.")
                continue
            break
        
        # Solicitar email
        while True:
            email = input("Email de GitHub: ").strip()
            if not email:
                print("❌ El email no puede estar vacío.")
                continue
            if "@" not in email or "." not in email.split("@")[1]:
                print("❌ El email no parece válido.")
                continue
            break
        
        # Solicitar token (opcional)
        print("\n📝 Token de GitHub (opcional pero recomendado):")
        print("   Puedes generarlo en: https://github.com/settings/tokens")
        token = getpass.getpass("Token (presiona Enter para omitir): ").strip()
        
        # Confirmar datos
        print("\n📋 Resumen de la cuenta a agregar:")
        print(f"  Nombre: {name}")
        print(f"  Username: {username}")
        print(f"  Email: {email}")
        print(f"  Token: {'✓ Configurado' if token else '❌ No configurado'}")
        
        confirm = input("\n¿Confirmar agregación? (s/n): ").strip().lower()
        if confirm != 's':
            print("❌ Operación cancelada.")
            return False
        
        return self.add_account(name, username, email, token)
    
    def add_account(self, name: str, username: str, email: str, token: str = "") -> bool:
        """Agregar una nueva cuenta de GitHub"""
        if name in self.accounts:
            print(f"La cuenta '{name}' ya existe. Usa 'update' para actualizarla.")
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
    
    def list_accounts(self) -> None:
        """Listar todas las cuentas configuradas"""
        if not self.accounts:
            print("No hay cuentas configuradas.")
            return
        
        print("\n📋 Cuentas configuradas:")
        print("-" * 50)
        for name, account in self.accounts.items():
            print(f"• {name}")
            print(f"  Username: {account['username']}")
            print(f"  Email: {account['email']}")
            print(f"  Token: {'✓ Configurado' if account['token'] else 'Sin configurar'}")
            print()
    
    def get_repo_info(self, repo_path: str = ".") -> Optional[Dict[str, str]]:
        """Obtener información del repositorio actual"""
        try:
            # Obtener URL remota del repositorio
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
            
            # Extraer username de la URL
            if "github.com" in remote_url:
                if remote_url.startswith("git@"):
                    # SSH: git@github.com:username/repo.git
                    username = remote_url.split(":")[1].split("/")[0]
                else:
                    # HTTPS: https://github.com/username/repo.git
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
        
        # Buscar cuenta que coincida con el username del repositorio
        for account_name, account_data in self.accounts.items():
            if account_data["username"].lower() == repo_username.lower():
                return account_name
        
        print(f"No se encontró una cuenta configurada para el usuario '{repo_username}'.")
        return None
    
    def switch_account_interactive(self) -> bool:
        """Cambiar la configuración de git de forma interactiva"""
        if not self.accounts:
            print("❌ No hay cuentas configuradas. Usa 'add' primero.")
            return False
        
        print("\n🔄 Seleccionar cuenta para cambiar:")
        print("=" * 40)
        
        # Mostrar cuentas numeradas
        account_list = list(self.accounts.keys())
        for i, name in enumerate(account_list, 1):
            account = self.accounts[name]
            print(f"{i}. {name} (@{account['username']})")
        
        while True:
            try:
                choice = input(f"\nSelecciona una cuenta (1-{len(account_list)}): ").strip()
                if not choice:
                    print("❌ Debes seleccionar una cuenta.")
                    continue
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(account_list):
                    selected_account = account_list[choice_num - 1]
                    return self.switch_account(selected_account)
                else:
                    print(f"❌ Elige un número entre 1 y {len(account_list)}.")
            except ValueError:
                print("❌ Ingresa un número válido.")
    
    def switch_account(self, account_name: str, repo_path: str = ".") -> bool:
        """Cambiar la configuración de git para usar la cuenta especificada"""
        if account_name not in self.accounts:
            print(f"La cuenta '{account_name}' no existe.")
            return False
        
        account = self.accounts[account_name]
        
        try:
            # Configurar usuario y email de git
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
    
    def auto_switch(self, repo_path: str = ".") -> bool:
        """Detectar automáticamente y cambiar a la cuenta correcta (solo una vez por repositorio)"""
        print("🔍 Verificando configuración para el repositorio actual...")
        
        # Primero verificar si ya hay una cuenta asociada a este repositorio
        mapped_account = self.get_repo_account_mapping(repo_path)
        if mapped_account:
            print(f"✓ Repositorio ya configurado para usar la cuenta '{mapped_account}'")
            return self.switch_account(mapped_account, repo_path)
        
        # Si no hay mapeo, detectar automáticamente
        print("🔍 Detectando cuenta para el repositorio actual...")
        account_name = self.detect_account(repo_path)
        
        if account_name:
            # Guardar la asociación para futuros usos
            if self.save_repo_mapping(repo_path, account_name):
                print(f"✓ Asociación guardada: repositorio -> cuenta '{account_name}'")
            return self.switch_account(account_name, repo_path)
        else:
            print("No se pudo detectar automáticamente la cuenta.")
            print("Usa 'list' para ver las cuentas disponibles y 'switch <nombre>' para cambiar manualmente.")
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
    print("3. � Cambiar de cuenta en GitHub")
    print("4. � Listar cuentas configuradas")
    print("5. 🔍 Detectar cuenta del repositorio actual")
    print("6. 🔄 Cambiar cuenta manualmente")
    print("7. ⚡ Detección y cambio automático (una vez)")
    print("8. 🗑️  Limpiar asociación del repositorio")
    print("9. ⚙️  Ver configuración actual de git")
    print("10. ❓ Ayuda")
    print("11. 🚪 Salir")
    print("="*50)


def main():
    """Función principal del script"""
    manager = GitHubAccountManager()
    
    # Si hay argumentos, usar modo CLI
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "switch-account":
            manager.switch_github_account()
        elif command == "add":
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
                print("Uso: switch <nombre_cuenta>")
        elif command == "auto":
            manager.auto_switch()
        elif command == "clear":
            if manager.clear_repo_mapping():
                print("✓ Asociación del repositorio eliminada.")
            else:
                print("❌ No se pudo eliminar la asociación del repositorio.")
        elif command == "current":
            manager.get_current_config()
        elif command == "help":
            print("GitHub Account Manager - Ayuda")
            print("\nEste script te permite gestionar múltiples cuentas de GitHub")
            print("y configurar automáticamente la cuenta correcta para cada repositorio.\n")
            print("Modo interactivo: python github_account_manager.py")
            print("Modo CLI: python github_account_manager.py <comando> [argumentos]")
            print("\nComandos adicionales:")
            print("  add-auto                          - Agregar cuenta con detección automática")
        else:
            print(f"Comando desconocido: {command}")
            print("Usa 'help' para ver los comandos disponibles.")
        return
    
    # Modo interactivo
    while True:
        show_menu()
        
        try:
            choice = input("\nSelecciona una opción (1-11): ").strip()
            
            if choice == "1":
                manager.add_account_auto_detect()
            
            elif choice == "2":
                manager.add_account_interactive()
            
            elif choice == "3":
                manager.switch_github_account()
            
            elif choice == "4":
                manager.list_accounts()
            
            elif choice == "5":
                repo_info = manager.get_repo_info()
                if repo_info:
                    print(f"\n📁 Información del repositorio:")
                    print(f"  Username: {repo_info['username']}")
                    print(f"  URL: {repo_info['remote_url']}")
                    
                    account_name = manager.detect_account()
                    if account_name:
                        print(f"  Cuenta detectada: {account_name}")
            
            elif choice == "6":
                manager.switch_account_interactive()
            
            elif choice == "7":
                manager.auto_switch()
            
            elif choice == "8":
                mapped_account = manager.get_repo_account_mapping()
                if mapped_account:
                    print(f"\n📁 Repositorio actualmente asociado a: {mapped_account}")
                    confirm = input("¿Deseas eliminar esta asociación? (s/n): ").strip().lower()
                    if confirm == 's':
                        if manager.clear_repo_mapping():
                            print("✓ Asociación eliminada. El repositorio se detectará automáticamente la próxima vez.")
                        else:
                            print("❌ Error al eliminar la asociación.")
                else:
                    print("\n📁 Este repositorio no tiene asociación guardada.")
            
            elif choice == "9":
                manager.get_current_config()
            
            elif choice == "10":
                print("\n❓ Ayuda - GitHub Account Manager")
                print("="*40)
                print("Este script te permite gestionar múltiples cuentas de GitHub")
                print("y configurar automáticamente la cuenta correcta para cada repositorio.\n")
                print("🔧 Características:")
                print("• Agregar múltiples cuentas de GitHub")
                print("• Detección automática de cuenta por repositorio (solo una vez)")
                print("• Detección automática desde sesión de GitHub")
                print("• Cambiar entre cuentas de GitHub")
                print("• Cambio automático de configuración de git")
                print("• Soporte para repositorios SSH y HTTPS")
                print("• Asociación persistente repositorio-cuenta\n")
                print("📖 Uso:")
                print("1. Agrega tus cuentas con las opciones 1, 2 o 3")
                print("2. Entra a cualquier repositorio de GitHub")
                print("3. Usa la opción 7 para detección y cambio automático")
                print("4. La próxima vez que uses la opción 7, usará la cuenta guardada")
                print("5. Usa la opción 8 para limpiar la asociación si necesitas cambiarla\n")
                print("🌐 Detección automática (opción 1):")
                print("• Verifica si ya tienes una sesión activa en GitHub")
                print("• Detecta tu cuenta si estás logueado")
                print("• Intenta obtener username y email automáticamente")
                print("• Requiere GitHub CLI (gh) o acceso a la API\n")
                print("🔄 Cambiar de cuenta (opción 3):")
                print("• Muestra tu sesión actual de GitHub")
                print("• Permite cambiar de cuenta en GitHub")
                print("• Ofrece agregar la nueva cuenta al gestor")
                print("• Funciona con navegador o GitHub CLI\n")
                print("🌐 Generar Token de GitHub:")
                print("1. Ve a https://github.com/settings/tokens")
                print("2. Click en 'Generate new token'")
                print("3. Selecciona los permisos necesarios")
                print("4. Copia el token y agrégalo cuando se solicite\n")
                
            elif choice == "11":
                print("\n👋 ¡Hasta luego!")
                break
            
            else:
                print("❌ Opción no válida. Por favor, selecciona un número del 1 al 11.")
        
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
        
        # Pausa antes de mostrar el menú nuevamente
        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    main()
