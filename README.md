# 🎨 Générateur d'Images IA

Application complète de génération d'images avec intelligence artificielle utilisant OpenAI DALL-E.

## ✨ Fonctionnalités

- 🔐 **Authentification** : Système sécurisé email/mot de passe
- 🎨 **Génération d'images** : OpenAI DALL-E avec options avancées
- ⏱️ **Timer en temps réel** : Barre de progression pendant la génération
- 📱 **Interface moderne** : Design professionnel et responsive
- 📝 **Historique 24h** : Sauvegarde privée de vos créations
- ⬇️ **Téléchargement** : Export facile de vos images
- 🔄 **Auto-nettoyage** : Images supprimées après 24h

## 🚀 Déploiement Gratuit

### Option 1: Vercel + Railway (Recommandé)

#### Frontend sur Vercel
1. Allez sur [vercel.com](https://vercel.com)
2. Connectez votre compte GitHub
3. Importez ce repository
4. Vercel détecte automatiquement React
5. Déployez !

#### Backend sur Railway  
1. Allez sur [railway.app](https://railway.app)
2. Connectez GitHub et sélectionnez ce repo
3. Railway détecte automatiquement FastAPI
4. Ajoutez PostgreSQL depuis le dashboard
5. Configurez les variables d'environnement :
   ```
   EMERGENT_LLM_KEY=sk-emergent-e4e8087A5C088B84cE
   JWT_SECRET=votre-secret-jwt-securise
   DATABASE_URL=[Railway le génère automatiquement]
   ```

### Variables d'Environnement Requises

**Backend (Railway) :**
- `EMERGENT_LLM_KEY` : Votre clé universelle Emergent
- `JWT_SECRET` : Clé secrète pour JWT (générez-en une sécurisée)
- `DATABASE_URL` : URL PostgreSQL (Railway la génère)

**Frontend (Vercel) :**
- `REACT_APP_BACKEND_URL` : URL de votre backend Railway

## 🛠️ Développement Local

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --reload
```

### Frontend  
```bash
cd frontend
npm install
npm start
```

## 📊 Limites Gratuites

### Vercel (Frontend)
- ✅ 100 GB/mois de bande passante
- ✅ Déploiements illimités
- ✅ Domaine personnalisé gratuit

### Railway (Backend)
- ✅ 500h d'exécution/mois
- ✅ PostgreSQL 1GB gratuit
- ✅ Déploiements depuis GitHub

### Emergent LLM Key
- ✅ 2 crédits gratuits (rechargeable)
- ✅ Accès OpenAI, Anthropic, Google

## 📁 Structure du Projet

```
/
├── backend/              # API FastAPI
│   ├── server.py        # Application principale
│   ├── requirements.txt # Dépendances Python
│   └── .env            # Variables d'environnement
├── frontend/            # Interface React
│   ├── src/
│   │   ├── App.js      # Composant principal
│   │   └── App.css     # Styles
│   └── package.json    # Dépendances Node.js
├── railway.json        # Configuration Railway
├── vercel.json         # Configuration Vercel
└── README.md           # Documentation
```

## 🔧 Technologies Utilisées

- **Frontend** : React, Tailwind CSS, Shadcn/UI
- **Backend** : FastAPI, PostgreSQL, JWT
- **IA** : OpenAI DALL-E via Emergent LLM Key
- **Hébergement** : Vercel + Railway (gratuit)

## 🎯 Utilisation

1. **Créez un compte** avec votre email
2. **Connectez-vous** à l'interface
3. **Décrivez votre image** dans le prompt
4. **Choisissez les options** (modèle, taille, style)
5. **Générez** et attendez ~30-60 secondes
6. **Téléchargez** vos créations depuis l'historique

## 🆘 Support

Pour toute question sur le déploiement ou l'utilisation, consultez :
- [Documentation Vercel](https://vercel.com/docs)
- [Documentation Railway](https://docs.railway.app)
- [Emergent Platform](https://emergent.sh)

---

**Créé avec ❤️ sur Emergent Platform**