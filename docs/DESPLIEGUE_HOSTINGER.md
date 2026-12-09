# Despliegue de ValoPlay en Hostinger

Hay dos caminos según el plan que tengas. Primero generá el paquete:

```powershell
python scripts/make_zip.py
```

Eso crea `entregables/valoplay_hostinger.zip` (sin base de datos, caché ni claves).

## Opción A: VPS (la más segura)

1. Subí el zip al VPS y descomprimilo en `/var/www/valoplay`
   (por SSH: `scp valoplay_hostinger.zip root@IP:/root/` y luego `apt install unzip -y && unzip valoplay_hostinger.zip -d /var/www/valoplay`).
2. Ejecutá el instalador (instala Python, Nginx, el servicio y genera la clave secreta):
   ```bash
   cd /var/www/valoplay
   sudo bash deploy/install_vps.sh TU_DOMINIO_O_IP
   ```
3. Abrí `http://TU_DOMINIO_O_IP/`.
4. HTTPS con dominio: `apt install -y certbot python3-certbot-nginx && certbot --nginx -d TU_DOMINIO`.

Comandos útiles: `systemctl status valoplay`, `journalctl -u valoplay -n 50`, `systemctl restart valoplay`.

## Opción B: hosting compartido con "Python App" (si tu plan lo incluye)

Verificá en hPanel si tu plan tiene la herramienta de aplicaciones Python; si no, usá un VPS.

1. Subí el contenido del zip a la carpeta de la app (File Manager o FTP).
2. Creá la aplicación Python: versión 3.10 o superior, archivo de inicio `passenger_wsgi.py`, variable `application`.
3. Instalá las dependencias desde el panel con `requirements.txt` (o `pip install -r requirements.txt` en la terminal del entorno virtual que te indique el panel).
4. Definí la variable de entorno `VALOPLAY_SECRET` con un valor largo (o creá un archivo `.env` con esa línea).
5. Reiniciá la aplicación y abrí el dominio.

Si `imageio-ffmpeg` no se puede instalar en tu plan, la app funciona igual y solo falla la exportación a `.mov` (avisa y descarga el `.webm`).

## Chequeo después de subir

- Inicio carga y muestra el contador de agentes.
- Ruleta de agentes: elegir rol y girar.
- Kill feed: guardar y exportar `.mov`.
- Aim trainer: jugar y ver el ranking.
- Adivina el agente rival: crear sala y abrirla desde otro navegador.

## Notas

- La base de datos es `instance/valoplay.db`. Hacé copia de ese archivo de vez en cuando: si se borra la carpeta `instance/`, se pierden rankings e historial.
- Usá 2 workers de Gunicorn como máximo (SQLite no se lleva bien con muchas escrituras en paralelo).
- Los íconos de agentes y armas se cargan desde internet, así que el servidor necesita salida a `media.valorant-api.com`.
