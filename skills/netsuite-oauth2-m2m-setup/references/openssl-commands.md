# Key and certificate commands (run by the user, on their machine)

These are the commands Oracle documents for the Certificate Conditions topic. Output files are
`private.pem` (secret, never share, never commit) and `public.pem` (the certificate you upload).
Add `*.pem` to `.gitignore` before you generate anything inside a repository.

## ES256 (P-256)

```bash
openssl req -new -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -pkeyopt ec_param_enc:named_curve -nodes -days 365 -out public.pem -keyout private.pem
```

JWT header `alg`: `ES256`.

## ES512 (P-521)

```bash
openssl req -new -x509 -newkey ec -pkeyopt ec_paramgen_curve:secp521r1 -pkeyopt ec_param_enc:named_curve -nodes -days 365 -out public.pem -keyout private.pem
```

JWT header `alg`: `ES512`.

## PS256 (RSA-PSS, 4096 bit)

```bash
openssl req -new -x509 -newkey rsa:4096 -keyout private.pem -sigopt rsa_padding_mode:pss -sha256 -sigopt rsa_pss_saltlen:64 -out public.pem -nodes -days 365
```

JWT header `alg`: `PS256`.

## Notes
- NetSuite also lists `ES384`, `PS384` and `PS512` as valid `alg` values and accepts EC keys of 384
  bits. Oracle's page gives commands only for the three above. If you use a P-384 key, set
  `ec_paramgen_curve:secp384r1` and `alg` `ES384`, and test in a sandbox (verify in your account).
- Allowed key sizes: RSA 3072 or 4096 bits. EC 256, 384 or 521 bits.
- `-days 365` is a choice. NetSuite shortens anything longer than two years to two years.
- `-nodes` writes the private key unencrypted. For anything beyond a sandbox, protect the file with
  filesystem permissions or keep it in a secret store.
- Check what you made:
  `openssl x509 -in public.pem -noout -subject -dates` (dates and subject)
  `openssl x509 -in public.pem -noout -text | grep -i "public key algorithm"`
- Only `public.pem` is uploaded. If a file starts with `-----BEGIN PRIVATE KEY-----`, it must not
  leave the machine.
- Plan rotation: create the next certificate and mapping before the old one expires (up to five
  active certificates per integration, entity and role combination), switch the client to the new
  `kid`, then revoke the old mapping.
