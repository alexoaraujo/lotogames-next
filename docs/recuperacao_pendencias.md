# Recuperação de componentes e definições originais — Etapa 10

O inventário Git congelado d994f92119cf7caa7dd91dc8c374771aeb25dbd2 tem 14 DLLs (12 gerenciadas, 2 BoletoWeb nativas). Não foram localizados outros OCX/TLB/OLB/VBP/CLS/BAS/IDL/EXE. A busca atual nos arquivos do projeto retornou somente dbBingo.sql e dvVideoBingo.sql; ambos foram relidos e contêm 177 e 105 CREATE TABLE, respectivamente, nenhuma declaração CREATE/ALTER PROCEDURE ou VIEW. A recuperação de .MDF/.LDF e do instalador histórico não foi efetuada. Os contratos já recuperados não provam os corpos originais.

## Procedimento de recuperação autorizado, somente leitura
1. Preservar backup/instalador e calcular SHA-256. Trabalhar em cópia isolada, sem registrar DLLs no sistema principal.
2. Inventariar binários, manifests, configurações IIS e registros COM exportados por administrador autorizado; registrar versão, hash, origem e arquitetura. Não incluir credenciais/segredos.
3. Em clone SQL Server restaurado, executar `tools/export_catalog_sqlserver.sql` sob conta de leitura com VIEW DEFINITION. Verificar permissões, objetos criptografados e versão do SQL Server; SQL Server 2000 não suporta os catálogos sys modernos.
4. Conferir nomes, parâmetros e dependências com os 12 contratos em evidência. Guardar definições em área restrita de evidências, não no runtime novo.
5. Se não houver definição original, manter reconstruções claramente candidatas e confirmar decisões de negócio de forma independente.

Nenhum comando de registro COM, recuperação de senha ou conexão ao legado foi executado. A busca por arquivos históricos ausentes não equivale à prova de inexistência no servidor original.
