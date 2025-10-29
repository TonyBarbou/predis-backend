# Security Policy

## Sensitive Information

### Environment Variables

**NEVER commit the `.env` file to version control.** This file contains:
- Database credentials (username, password)
- Database host and connection details

Always use the `.env.example` template and fill in actual credentials locally.

### Best Practices

1. **Credentials Management**
   - Store `.env` file locally only
   - Use different credentials for dev/staging/production
   - Rotate passwords regularly
   - Use strong, unique passwords

2. **Database Security**
   - Enable SSL/TLS for database connections
   - Use read-only credentials where possible
   - Implement row-level security (RLS) in Supabase
   - Regularly review database access logs

3. **Code Security**
   - No hardcoded credentials in source code
   - Parameterized queries to prevent SQL injection
   - Input validation on all user inputs
   - Error messages don't expose sensitive data

4. **Network Security**
   - Use VPN when connecting to production database
   - Whitelist IP addresses in Supabase if possible
   - Enable MFA on Supabase account

## Data Privacy

### Output Data
- Forecast results may contain business-sensitive information
- `output_data/` directory is excluded from git (.gitignore)
- CSV exports should be treated as confidential

### Database Access
- Use principle of least privilege
- Grant only necessary permissions
- Separate credentials for different environments

## Reporting Security Issues

If you discover a security vulnerability:
1. **DO NOT** create a public GitHub issue
2. Contact the development team directly
3. Provide details: affected component, reproduction steps, potential impact

## Dependencies

### Regular Updates
Keep dependencies up to date to patch security vulnerabilities:

```bash
pip install --upgrade -r requirements.txt
```

### Vulnerability Scanning
Recommended tools:
- `pip-audit` for Python dependency scanning
- GitHub Dependabot (enable in repo settings)

## Production Deployment

### Checklist
- [ ] Environment variables configured via secure method (not .env file)
- [ ] Database credentials use read/write separation
- [ ] SSL/TLS enabled for all connections
- [ ] Logging configured (without exposing sensitive data)
- [ ] Error handling doesn't leak system information
- [ ] Access controls verified
- [ ] Backup strategy in place
- [ ] Monitoring and alerting configured

## Compliance

### Data Handling
- Forecasting data may be subject to business confidentiality
- Follow organizational data classification policies
- Implement data retention policies

### Audit Trail
- All forecast runs are logged with timestamps in `runs` table
- Database changes are traceable via run_id
- Consider implementing user attribution for auditing

## Contact

For security concerns, contact: [Your Security Team Contact]
