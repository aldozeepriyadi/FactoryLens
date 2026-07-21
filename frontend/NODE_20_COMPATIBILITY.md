# Node.js 20.11 Compatibility

This frontend is compatible with Node.js `v20.11.0` and npm `10.x`.

Pinned build tooling:

- Vite `6.4.3`
- `@vitejs/plugin-react` `4.7.0`
- TypeScript `5.7.3`

Clean installation on Windows PowerShell:

```powershell
cd D:\factorylens-fullstack\factorylens\frontend
Remove-Item -Recurse -Force node_modules -ErrorAction SilentlyContinue
npm config set registry https://registry.npmjs.org/
npm cache verify
npm install
npm run dev
```

Do not delete the included `package-lock.json` unless dependency resolution needs to be recreated.
