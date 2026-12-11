# Aspireon Film Academy Website

- `index.html`, `logo.png` - static website (set `ODOO_ENDPOINT` in index.html)
- `otm_aspireon_leads/` - Odoo 19 module exposing `POST /aspireon/lead` which creates `crm.lead`

## Deploy (Odoo)
```bash
sudo systemctl stop elysians
sudo -u odoo /path/to/odoo-bin -c /etc/odoo.conf -d YOUR_DB -i otm_aspireon_leads --stop-after-init
sudo systemctl start elysians
```
