# 💰 Dashboard de Finanças Pessoais

> App de gestão de finanças pessoais com gráficos interativos, desenvolvida em Python puro — sem dependências externas.

![Python](https://img.shields.io/badge/Python-3.6+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTML](https://img.shields.io/badge/HTML5-Interface-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-Gráficos-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)
![License](https://img.shields.io/badge/License-REBELO49-22c55e?style=for-the-badge&logo=github&logoColor=white)
![Status](https://img.shields.io/badge/Status-Concluído-7c6af7?style=for-the-badge)

---

## 🚀 Funcionalidades

- 💰 **Regista receitas e despesas** com categorias
- 📊 **Gráfico de pizza** — despesas por categoria
- 📈 **Gráfico de barras** — receitas vs despesas dos últimos 6 meses
- 🏦 **Resumo mensal** — total receitas, despesas, saldo e taxa de poupança
- 📅 **Filtro por mês** — navega entre os últimos 12 meses
- 🎛️ **Filtros** por tipo e categoria
- 💾 **Persistência** em JSON — os dados guardam entre sessões
- 🗑️ **Apagar transações** com confirmação

---

## 🗂️ Categorias

**Despesas:** Alimentação · Transporte · Saúde · Lazer · Casa · Educação · Roupa · Outro

**Receitas:** Salário · Freelance · Investimentos · Presente · Outro

---

## 🛠️ Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python 3 | Servidor HTTP e persistência de dados |
| HTML + CSS + JS | Interface web (dark mode) |
| Chart.js | Gráficos interativos |
| JSON | Persistência de dados |

---

## ⚡ Como executar

### Pré-requisitos
- Python 3.6 ou superior

### Passos

```bash
# 1. Clona o repositório
git clone https://github.com/Rebelo49/finance-dashboard.git
cd finance-dashboard

# 2. Corre a app
python3 financas.py
```

O browser abre automaticamente em `http://localhost:8769` 🎉

Para parar: **Ctrl + C**

---

## 🗂️ Estrutura do projeto

```
finance-dashboard/
├── financas.py      # Servidor HTTP + interface web
├── financas.json    # Dados guardados (criado automaticamente)
└── README.md
```

---

## 👤 Autor

**Pedro Rebelo**
- GitHub: [@Rebelo49](https://github.com/Rebelo49)

---

## 📄 Licença

REBELO49 © 2026
