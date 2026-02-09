# GitHub Account Manager

Script en Python para gestionar múltiples cuentas de GitHub y configurar automáticamente la cuenta correcta para cada repositorio.

## 🚀 Características

- **Gestión múltiple de cuentas**: Agrega y administra varias cuentas de GitHub
- **Detección automática**: Detecta automáticamente qué cuenta corresponde a cada repositorio
- **Configuración automática**: Cambia la configuración de git (usuario y email) automáticamente
- **Soporte SSH y HTTPS**: Funciona con repositorios clonados mediante SSH o HTTPS
- **Configuración persistente**: Guarda las cuentas en un archivo JSON
- **Modo interactivo**: Interfaz amigable con menú navegación
- **Entrada de datos segura**: Solicita todos los datos al usuario de forma interactiva

## 📋 Requisitos

- Python 3.6 o superior
- Git instalado
- Acceso a repositorios de GitHub

## 🛠️ Instalación

1. Descarga el script:
```bash
git clone <repositorio>
cd multicuenta\ git
```

2. Asegúrate de tener Python instalado:
```bash
python --version
```

## 📖 Uso

### Modo Interactivo (Recomendado)

Ejecuta el script sin argumentos para acceder al menú interactivo:

```bash
python github_account_manager.py
```

El menú te mostrará las siguientes opciones:

1. **📝 Agregar nueva cuenta** - Solicita todos los datos de forma interactiva
2. **📋 Listar cuentas configuradas** - Muestra todas las cuentas guardadas
3. **🔍 Detectar cuenta del repositorio actual** - Identifica qué cuenta corresponde al repo
4. **🔄 Cambiar cuenta manualmente** - Selección interactiva de cuenta
5. **⚡ Detección y cambio automático** - Todo en un paso
6. **⚙️ Ver configuración actual de git** - Muestra usuario y email actuales
7. **❓ Ayuda** - Muestra instrucciones detalladas
8. **🚪 Salir** - Cierra el programa

### Proceso de Agregar Cuenta

Al seleccionar la opción 1, el script te solicitará:

1. **Nombre descriptivo**: Un identificador único (ej: personal, trabajo)
2. **Username de GitHub**: Tu usuario de GitHub
3. **Email de GitHub**: El email asociado a tu cuenta
4. **Token (opcional)**: Token de acceso para operaciones API

El token se ingresa de forma segura (sin mostrar en pantalla) y es opcional pero recomendado.

### Modo CLI (Línea de Comandos)

También puedes usar el script con comandos directos:

```bash
# Agregar cuenta (todos los datos como parámetros)
python github_account_manager.py add personal miusername personal@email.com

# Listar cuentas
python github_account_manager.py list

# Detección automática
python github_account_manager.py auto

# Cambio manual
python github_account_manager.py switch personal

# Ver configuración actual
python github_account_manager.py current

# Ayuda
python github_account_manager.py help
```

## 📁 Estructura de archivos

```
multicuenta git/
├── github_account_manager.py    # Script principal
├── github_accounts.json         # Archivo de configuración (se crea automáticamente)
├── README.md                    # Este archivo
└── ejemplo_uso.bat              # Script de ejemplo para Windows
```

## 🔧 Funcionamiento

### Detección automática

El script funciona de la siguiente manera:

1. **Obtiene la URL remota** del repositorio con `git remote get-url origin`
2. **Extrae el username** de la URL (soporta SSH y HTTPS)
3. **Busca la cuenta** configurada que coincida con ese username
4. **Configura git** con el usuario y email de esa cuenta

### Formatos de URL soportados

- **SSH**: `git@github.com:username/repo.git`
- **HTTPS**: `https://github.com/username/repo.git`

## 📝 Ejemplos de uso

### Escenario 1: Primera configuración

```bash
# Iniciar el script
python github_account_manager.py

# Seleccionar opción 1 para agregar cuenta personal
# Ingresar:
#   Nombre: personal
#   Username: miusuario
#   Email: mi@email.com
#   Token: [opcional]

# Seleccionar opción 1 para agregar cuenta de trabajo
# Ingresar:
#   Nombre: trabajo
#   Username: workuser
#   Email: work@empresa.com
#   Token: [opcional]
```

### Escenario 2: Uso diario

```bash
# En repositorio personal
cd ~/projects/personal-repo
python github_account_manager.py
# Seleccionar opción 5 (detección y cambio automático)

# En repositorio de trabajo
cd ~/projects/work-repo
python github_account_manager.py
# Seleccionar opción 5 (detección y cambio automático)
```

### Escenario 3: Verificación

```bash
# Ver configuración actual
python github_account_manager.py
# Seleccionar opción 6

# Ver qué cuenta detectaría
python github_account_manager.py
# Seleccionar opción 3
```

## 🎯 Características de entrada de datos

### Validación de datos

- **Nombre**: No puede estar vacío ni repetirse
- **Username**: Requerido, no puede estar vacío
- **Email**: Validación básica de formato
- **Token**: Entrada segura sin eco en pantalla

### Confirmación de datos

Antes de guardar, el script muestra un resumen:
```
📋 Resumen de la cuenta a agregar:
  Nombre: personal
  Username: miusuario
  Email: mi@email.com
  Token: ✓ Configurado

¿Confirmar agregación? (s/n):
```

## 🔒 Seguridad

- Los tokens de GitHub se guardan en texto plano en el archivo `github_accounts.json`
- El token se ingresa de forma segura (sin mostrar en pantalla)
- Asegúrate de proteger este archivo y no compartirlo
- Considera usar variables de entorno para mayor seguridad

## 🌐 Generar Token de GitHub

1. Ve a https://github.com/settings/tokens
2. Click en "Generate new token"
3. Selecciona los permisos necesarios (repo, gist, etc.)
4. Copia el token y agrégalo cuando el script lo solicite

## 🐛 Solución de problemas

### Error: "No se pudo obtener la URL del repositorio remoto"

- Asegúrate de estar en un directorio con un repositorio git
- Verifica que el repositorio tenga un remote llamado `origin`
- Ejecuta `git remote -v` para verificar los remotos configurados

### Error: "No se encontró una cuenta configurada para el usuario"

- Asegúrate de haber agregado la cuenta correcta
- Verifica que el username coincida exactamente
- Usa la opción 3 del menú para ver qué username detecta el script

### Error: "Error cambiando la configuración de git"

- Asegúrate de tener git instalado
- Verifica permisos de escritura en el directorio del repositorio
- Intenta ejecutar como administrador si es necesario

## 📄 Licencia

MIT License - Puedes usar y modificar este script libremente.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Crea un issue o envía un pull request.
