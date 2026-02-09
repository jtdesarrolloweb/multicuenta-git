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
from pathlib import Path
from typing import Dict, Optional, List
import getpass


class GitHubAccountManager:
    def __init__(self, config_file: str = "github_accounts.json"):
        self.config_file = Path(config_file)
        self.accounts = self.load_accounts()
        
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
    
    def save_accounts(self) -> bool:
        """Guardar cuentas en el archivo de configuración"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.accounts, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error guardando configuración: {e}")
            return False
    
    def add_account_interactive(self) -> bool:
        """Agregar una nueva cuenta de GitHub de forma interactiva"""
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
        """Detectar automáticamente y cambiar a la cuenta correcta"""
        print("🔍 Detectando cuenta para el repositorio actual...")
        
        account_name = self.detect_account(repo_path)
        if account_name:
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
    print("1. 📝 Agregar nueva cuenta")
    print("2. 📋 Listar cuentas configuradas")
    print("3. 🔍 Detectar cuenta del repositorio actual")
    print("4. 🔄 Cambiar cuenta manualmente")
    print("5. ⚡ Detección y cambio automático")
    print("6. ⚙️  Ver configuración actual de git")
    print("7. ❓ Ayuda")
    print("8. 🚪 Salir")
    print("="*50)


def main():
    """Función principal del script"""
    manager = GitHubAccountManager()
    
    # Si hay argumentos, usar modo CLI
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
        elif command == "current":
            manager.get_current_config()
        elif command == "help":
            print("GitHub Account Manager - Ayuda")
            print("\nEste script te permite gestionar múltiples cuentas de GitHub")
            print("y configurar automáticamente la cuenta correcta para cada repositorio.\n")
            print("Modo interactivo: python github_account_manager.py")
            print("Modo CLI: python github_account_manager.py <comando> [argumentos]")
        else:
            print(f"Comando desconocido: {command}")
            print("Usa 'help' para ver los comandos disponibles.")
        return
    
    # Modo interactivo
    while True:
        show_menu()
        
        try:
            choice = input("\nSelecciona una opción (1-8): ").strip()
            
            if choice == "1":
                manager.add_account_interactive()
            
            elif choice == "2":
                manager.list_accounts()
            
            elif choice == "3":
                repo_info = manager.get_repo_info()
                if repo_info:
                    print(f"\n📁 Información del repositorio:")
                    print(f"  Username: {repo_info['username']}")
                    print(f"  URL: {repo_info['remote_url']}")
                    
                    account_name = manager.detect_account()
                    if account_name:
                        print(f"  Cuenta detectada: {account_name}")
            
            elif choice == "4":
                manager.switch_account_interactive()
            
            elif choice == "5":
                manager.auto_switch()
            
            elif choice == "6":
                manager.get_current_config()
            
            elif choice == "7":
                print("\n❓ Ayuda - GitHub Account Manager")
                print("="*40)
                print("Este script te permite gestionar múltiples cuentas de GitHub")
                print("y configurar automáticamente la cuenta correcta para cada repositorio.\n")
                print("🔧 Características:")
                print("• Agregar múltiples cuentas de GitHub")
                print("• Detección automática de cuenta por repositorio")
                print("• Cambio automático de configuración de git")
                print("• Soporte para repositorios SSH y HTTPS\n")
                print("📖 Uso:")
                print("1. Agrega tus cuentas con la opción 1")
                print("2. Entra a cualquier repositorio de GitHub")
                print("3. Usa la opción 5 para detección y cambio automático")
                print("4. ¡Listo! Tus commits se harán con la cuenta correcta\n")
                print("🌐 Generar Token de GitHub:")
                print("1. Ve a https://github.com/settings/tokens")
                print("2. Click en 'Generate new token'")
                print("3. Selecciona los permisos necesarios")
                print("4. Copia el token y agrégalo en la opción 1\n")
                
            elif choice == "8":
                print("\n👋 ¡Hasta luego!")
                break
            
            else:
                print("❌ Opción no válida. Por favor, selecciona un número del 1 al 8.")
        
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
        
        # Pausa antes de mostrar el menú nuevamente
        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    main()
