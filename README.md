# GitHub Account Manager

Script en Python para gestionar múltiples cuentas de GitHub y configurar automáticamente la cuenta correcta para cada repositorio.

## 🚀 Características

- **Gestión múltiple de cuentas**: Agrega y administra varias cuentas de GitHub
- **Detección automática**: Detecta automáticamente qué cuenta corresponde a cada repositorio
- **Detección desde navegador**: Abre GitHub y detecta la cuenta logueada automáticamente
- **Configuración automática**: Cambia la configuración de git (usuario y email) automáticamente
- **Asociación persistente**: Guarda la asociación repositorio-cuenta para no volver a preguntar
- **Soporte SSH y HTTPS**: Funciona con repositorios clonados mediante SSH o HTTPS
- **Configuración persistente**: Guarda las cuentas en un archivo JSON
- **Modo interactivo**: Interfaz amigable con menú navegación
- **Entrada de datos segura**: Solicita todos los datos al usuario de forma interactiva

## 📋 Requisitos

- Python 3.6 o superior
- Git instalado
- Acceso a repositorios de GitHub
- **GitHub CLI (gh)** - Recomendado para detección automática
- Navegador web para detección automática de cuentas

## 🛠️ Instalación

1. Descarga el script:
```bash
git clone https://github.com/jtdesarrolloweb/multicuenta-git
cd multicuenta\ git
```

2. Asegúrate de tener Python instalado:
```bash
python --version
```

3. (Opcional) Instala GitHub CLI para mejor detección automática:
```bash
# En Windows con Chocolatey
choco install gh

# En Windows con Scoop
scoop install gh

# En macOS con Homebrew
brew install gh

# En Linux
sudo apt install gh  # Ubuntu/Debian
sudo dnf install gh  # Fedora
```

## 📖 Uso

### Modo Interactivo (Recomendado)

Ejecuta el script sin argumentos para acceder al menú interactivo:

```bash
python github_account_manager.py
```

El menú te mostrará las siguientes opciones:

1. **🌐 Agregar cuenta con detección automática** - Abre GitHub y detecta tu cuenta
2. **📝 Agregar cuenta manualmente** - Solicita todos los datos de forma interactiva
3. **📋 Listar cuentas configuradas** - Muestra todas las cuentas guardadas
4. **🔍 Detectar cuenta del repositorio actual** - Identifica qué cuenta corresponde al repo
5. **🔄 Cambiar cuenta manualmente** - Selección interactiva de cuenta
6. **⚡ Detección y cambio automático (una vez)** - Detecta y guarda la asociación
7. **🗑️ Limpiar asociación del repositorio** - Elimina la asociación guardada
8. **⚙️ Ver configuración actual de git** - Muestra usuario y email actuales
9. **❓ Ayuda** - Muestra instrucciones detalladas
10. **🚪 Salir** - Cierra el programa

### Proceso de Agregar Cuenta con Detección Automática

Al seleccionar la opción 1, el script:

1. **Abre GitHub** en tu navegador automáticamente
2. **Espera 10 segundos** para que inicies sesión si es necesario
3. **Detecta automáticamente** tu username y email usando:
   - GitHub CLI (gh) si está instalado
   - API de GitHub como alternativa
4. **Solicita solo**:
   - Nombre descriptivo (ej: personal, trabajo)
   - Email (si no se pudo detectar)
   - Token (opcional)
5. **Muestra resumen** para confirmación

### Proceso de Agregar Cuenta Manualmente

Al seleccionar la opción 2, el script te solicitará:

1. **Nombre descriptivo**: Un identificador único (ej: personal, trabajo)
2. **Username de GitHub**: Tu usuario de GitHub
3. **Email de GitHub**: El email asociado a tu cuenta
4. **Token (opcional)**: Token de acceso para operaciones API

El token se ingresa de forma segura (sin mostrar en pantalla) y es opcional pero recomendado.

### Modo CLI (Línea de Comandos)

También puedes usar el script con comandos directos:

```bash
# Agregar cuenta con detección automática
python github_account_manager.py add-auto

# Agregar cuenta (todos los datos como parámetros)
python github_account_manager.py add personal miusername personal@email.com

# Listar cuentas
python github_account_manager.py list

# Detección automática
python github_account_manager.py auto

# Cambio manual
python github_account_manager.py switch personal

# Limpiar asociación del repositorio
python github_account_manager.py clear

# Ver configuración actual
python github_account_manager.py current

# Ayuda
python github_account_manager.py help
```

## 📁 Estructura de archivos

```
multicuenta git/
├── github_account_manager.py         # Script principal
├── github_accounts.json              # Archivo de configuración de cuentas
├── repo_account_mapping.json         # Archivo de mapeo repositorio-cuenta
├── README.md                        # Este archivo
└── ejemplo_uso.bat                  # Script de ejemplo para Windows
```

## 🔧 Funcionamiento

### Detección automática con asociación persistente

El script funciona de la siguiente manera:

1. **Verifica si ya existe una asociación** para el repositorio actual
2. **Si existe**: Usa la cuenta guardada directamente sin preguntar
3. **Si no existe**: 
   - Obtiene la URL remota del repositorio con `git remote get-url origin`
   - Extrae el username de la URL (soporta SSH y HTTPS)
   - Busca la cuenta configurada que coincida con ese username
   - Configura git con el usuario y email de esa cuenta
   - **Guarda la asociación** para futuros usos

### Identificación única de repositorios

El script identifica cada repositorio de forma única usando:
- El directorio `.git` del repositorio (ruta absoluta)
- Esto permite que clones del mismo repositorio en diferentes directorios se traten como el mismo repositorio

### Archivos de configuración

- **`github_accounts.json`**: Contiene las cuentas de GitHub configuradas
- **`repo_account_mapping.json`**: Contiene las asociaciones repositorio-cuenta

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

### Escenario 2: Uso diario con asociación persistente

```bash
# En repositorio personal (primera vez)
cd ~/projects/personal-repo
python github_account_manager.py
# Seleccionar opción 5 (detección y cambio automático)
# Salida: ✓ Asociación guardada: repositorio -> cuenta 'personal'

# En repositorio personal (veces siguientes)
cd ~/projects/personal-repo
python github_account_manager.py
# Seleccionar opción 5
# Salida: ✓ Repositorio ya configurado para usar la cuenta 'personal'

# En repositorio de trabajo (primera vez)
cd ~/projects/work-repo
python github_account_manager.py
# Seleccionar opción 5
# Salida: ✓ Asociación guardada: repositorio -> cuenta 'trabajo'

# Si necesitas cambiar la cuenta de un repositorio
cd ~/projects/personal-repo
python github_account_manager.py
# Seleccionar opción 6 para limpiar la asociación
# Luego opción 5 para detectar y asociar una nueva cuenta
```

### Escenario 3: Verificación

```bash
# Ver configuración actual
python github_account_manager.py
# Seleccionar opción 7

# Ver qué cuenta detectaría
python github_account_manager.py
# Seleccionar opción 3

# Ver si el repositorio tiene asociación guardada
python github_account_manager.py
# Seleccionar opción 6
```

## 🎯 Características de asociación persistente

### ¿Cómo funciona la asociación?

1. **Primera vez**: El script detecta automáticamente la cuenta y la guarda
2. **Veces siguientes**: Usa la cuenta guardada sin necesidad de detectar
3. **Cambio de cuenta**: Puedes limpiar la asociación y volver a detectar

### Beneficios

- **Rapidez**: No necesita detectar la cuenta en cada uso
- **Consistencia**: Siempre usa la misma cuenta para el mismo repositorio
- **Flexibilidad**: Puedes cambiar la cuenta cuando lo necesites

### Archivos generados

- **`github_accounts.json`**: 
  ```json
  {
    "personal": {
      "username": "miusuario",
      "email": "mi@email.com",
      "token": "ghp_xxxxxxxxxxxx"
    }
  }
  ```

- **`repo_account_mapping.json`**: 
  ```json
  {
    "C:/Users/Usuario/projects/personal-repo/.git": "personal",
    "C:/Users/Usuario/projects/work-repo/.git": "trabajo"
  }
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
