# Laboratorio EV3 · OCY1102

Ejecutar los comandos desde esta carpeta con Docker Desktop en modo Linux, Docker Compose y Git.

## EF10 · CI/CD

Si recibiste el código como ZIP, inicializa el repositorio antes de iniciar Jenkins:

```powershell
git init -b main
git add .
git commit -m "Preparar laboratorio EV3"
docker compose -f docker-compose.yml -f docker-compose-ci.yml up -d --build jenkins
```

Abre http://127.0.0.1:18080. Si aparece el asistente, usa `docker compose -f docker-compose.yml -f docker-compose-ci.yml exec -T jenkins cat /var/jenkins_home/secrets/initialAdminPassword` y completa la configuración. Omite la clave de las capturas. El contenedor crea EF10-Pipeline y EF11-Seguridad con Pipeline script from SCM, rama `main` y repositorio Git local montado en solo lectura. El pipeline EF10 compila, prueba, ejecuta y archiva `hola.py`.

Para usar GitHub, crea un repositorio en tu cuenta, agrega su URL con `git remote add origin URL_DEL_REPO` y ejecuta `git push -u origin main`. Después reemplaza `file:///repo` por la URL de GitHub en ambos trabajos. Si el repositorio requiere autenticación, selecciona una credencial SCM de Jenkins.

## EF11 · Pruebas automatizadas

```powershell
docker compose up -d --build app
docker compose exec -T app python -m unittest discover -v
curl.exe -i -G --data-urlencode 'name=<b>TEST</b>' http://127.0.0.1:15000/hello
docker compose -f docker-compose.yml -f docker-compose-ci.yml up -d sonarqube
```

Flask responde con texto plano, `nosniff` y una política de contenido restrictiva. La regresión usa marcas HTML inocuas y comprueba el cuerpo y las cabeceras. El servicio se publica en la interfaz local de Windows.

En SonarQube (http://127.0.0.1:19000), configura el proyecto `actividad322-flask-dso` y genera un token de análisis propio. En Jenkins, configura el servidor `SonarQube-DSO` con URL interna `http://sonarqube:9000` y el token como Secret Text. En Manage Jenkins → Tools, agrega el scanner `SonarScanner-DSO`. Luego ejecuta EF11-Seguridad. Sus etapas compilan, prueban, analizan, generan el informe de dependencias y comprueban la instancia Flask. El pipeline usa la CLI de Dependency-Check 12.2.2 instalada en la imagen. Su primera consulta a NVD puede demorar y está sujeta a límites. Si cuentas con clave propia, configúrala mediante una credencial secreta y pásala al proceso como `NVD_API_KEY` con el parámetro `--nvdApiKeyEnvironmentVariable NVD_API_KEY`.

Para generar aparte el reporte pasivo de ZAP, crea `reportes` y ejecuta desde la misma carpeta:

```powershell
New-Item -ItemType Directory -Force reportes | Out-Null
$reportes = (Resolve-Path reportes).Path
docker run --rm --network ev3-lab_default --mount "type=bind,source=$reportes,target=/zap/wrk" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://app:5000/ -m 1 -r ZAP.html -J ZAP.json
```

## EF14 · Métricas y registros

```powershell
docker compose -f docker-compose.yml -f docker-compose-elk.yml up -d --build --wait
curl.exe -fsS 'http://127.0.0.1:15000/hello?name=TEST'
curl.exe -sS 'http://127.0.0.1:15000/ruta-prueba'
```

- Prometheus, http://127.0.0.1:19090/targets. Consulta `up{job="flask-lab"}` y `sum by (status) (lab_http_requests_total)`.
- Grafana, http://127.0.0.1:13000/d/ev3-flask. El panel ya se aprovisiona con Prometheus como fuente. Configura la cuenta al iniciar.
- Kibana, http://127.0.0.1:15601. En Discover crea o selecciona la vista `ev3-flask-*` con `@timestamp`. Busca `status:404` y ajusta el rango según la hora de las solicitudes.

Flask registra método, ruta normalizada, tiempo, estado y duración. Logstash lee el volumen de registros y Elasticsearch guarda eventos en índices diarios. Las interfaces publicadas quedan limitadas a loopback. Elasticsearch se usa sin autenticación dentro de la red privada de Docker para este ejercicio.

Para detener solo el laboratorio: `docker compose -f docker-compose.yml -f docker-compose-ci.yml -f docker-compose-elk.yml stop`.
