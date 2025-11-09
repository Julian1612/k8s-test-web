# Nginx Dockerfile für das Frontend
FROM nginx:stable-alpine

# Kopiere die statischen Dateien in das Nginx-Web-Root
COPY index.html /usr/share/nginx/html/index.html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]