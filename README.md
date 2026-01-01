
```bash
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout key.pem -out cert.pem -days 365 \
  -subj "/CN=localhost"
```

```bash
hypercorn main:app \
  --bind 0.0.0.0:8443 \
  --quic-bind 0.0.0.0:8443 \
  --certfile cert.pem \
  --keyfile key.pem
```

```bash
curl -k --http3 https://localhost:8443/_proto
curl -k --http3 https://localhost:8443/_h3_required

curl -k --http2 https://localhost:8443/_proto
curl -k --http2 https://localhost:8443/_h3_required -i
```