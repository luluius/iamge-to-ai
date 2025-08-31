import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Textarea } from './components/ui/textarea';
import { Badge } from './components/ui/badge';
import { Progress } from './components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Download, LogOut, Timer, Image as ImageIcon, Sparkles, Settings } from 'lucide-react';
import { Toaster, toast } from 'sonner';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = React.createContext();

const useAuth = () => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

const AuthProvider = ({ children }) => {
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [user, setUser] = useState(null);

  const login = (newToken) => {
    localStorage.setItem('token', newToken);
    setToken(newToken);
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  const value = {
    token,
    user,
    login,
    logout,
    isAuthenticated: !!token,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// Auth Components
const AuthForm = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const endpoint = isLogin ? '/auth/login' : '/auth/register';
      const response = await axios.post(`${API}${endpoint}`, {
        email,
        password,
      });

      login(response.data.access_token);
      toast.success(isLogin ? 'Connexion réussie !' : 'Compte créé avec succès !');
    } catch (error) {
      toast.error(
        error.response?.data?.detail || 
        (isLogin ? 'Erreur de connexion' : 'Erreur de création de compte')
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-md shadow-2xl border-0 bg-white/80 backdrop-blur-sm">
        <CardHeader className="text-center space-y-4">
          <div className="mx-auto w-16 h-16 bg-gradient-to-br from-slate-600 to-slate-800 rounded-2xl flex items-center justify-center">
            <Sparkles className="w-8 h-8 text-white" />
          </div>
          <CardTitle className="text-2xl font-light text-slate-800">
            {isLogin ? 'Connexion' : 'Créer un compte'}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Input
                type="email"
                placeholder="Email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="h-12 border-slate-200 focus:border-slate-400 focus:ring-slate-400"
              />
            </div>
            <div className="space-y-2">
              <Input
                type="password"
                placeholder="Mot de passe"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="h-12 border-slate-200 focus:border-slate-400 focus:ring-slate-400"
              />
            </div>
            <Button
              type="submit"
              className="w-full h-12 bg-slate-800 hover:bg-slate-700 text-white font-medium"
              disabled={loading}
            >
              {loading ? 'Chargement...' : (isLogin ? 'Se connecter' : 'Créer le compte')}
            </Button>
          </form>
          
          <div className="text-center">
            <button
              type="button"
              onClick={() => setIsLogin(!isLogin)}
              className="text-slate-600 hover:text-slate-800 text-sm transition-colors"
            >
              {isLogin ? 'Pas de compte ? Créer un compte' : 'Déjà un compte ? Se connecter'}
            </button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Image Generator Component
const ImageGenerator = () => {
  const [prompt, setPrompt] = useState('');
  const [model, setModel] = useState('gpt-image-1');
  const [size, setSize] = useState('1024x1024');
  const [style, setStyle] = useState('natural');
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [images, setImages] = useState([]);
  const [activeTab, setActiveTab] = useState('generate');
  const { token, logout } = useAuth();

  useEffect(() => {
    fetchMyImages();
  }, []);

  const fetchMyImages = async () => {
    try {
      const response = await axios.get(`${API}/my-images`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setImages(response.data);
    } catch (error) {
      console.error('Error fetching images:', error);
    }
  };

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (!prompt.trim()) {
      toast.error('Veuillez saisir une description !');
      return;
    }

    setLoading(true);
    setProgress(0);

    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 90) {
          clearInterval(progressInterval);
          return 90;
        }
        return prev + Math.random() * 15;
      });
    }, 1000);

    try {
      const response = await axios.post(
        `${API}/generate-image`,
        {
          prompt,
          model,
          size,
          style,
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      clearInterval(progressInterval);
      setProgress(100);
      
      toast.success('Image générée avec succès !');
      fetchMyImages();
      setActiveTab('history');
    } catch (error) {
      clearInterval(progressInterval);
      toast.error(
        error.response?.data?.detail || 'Erreur lors de la génération'
      );
    } finally {
      setLoading(false);
      setTimeout(() => setProgress(0), 1000);
    }
  };

  const downloadImage = (imageBase64, prompt, id) => {
    try {
      const link = document.createElement('a');
      link.download = `generated-image-${id}.png`;
      link.href = `data:image/png;base64,${imageBase64}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      toast.success('Image téléchargée !');
    } catch (error) {
      toast.error('Erreur lors du téléchargement');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-slate-200 sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-slate-600 to-slate-800 rounded-xl flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-xl font-light text-slate-800">Générateur d'Images IA</h1>
          </div>
          <Button
            onClick={logout}
            variant="outline"
            size="sm"
            className="text-slate-600 border-slate-300 hover:bg-slate-50"
          >
            <LogOut className="w-4 h-4 mr-2" />
            Déconnexion
          </Button>
        </div>
      </header>

      <div className="max-w-6xl mx-auto p-6">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-2 bg-white/60 backdrop-blur-sm">
            <TabsTrigger value="generate" className="space-x-2">
              <ImageIcon className="w-4 h-4" />
              <span>Générer</span>
            </TabsTrigger>
            <TabsTrigger value="history" className="space-x-2">
              <Timer className="w-4 h-4" />
              <span>Historique (24h)</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="generate" className="space-y-6">
            <Card className="shadow-xl border-0 bg-white/80 backdrop-blur-sm">
              <CardHeader>
                <CardTitle className="flex items-center space-x-2 text-slate-800">
                  <Settings className="w-5 h-5" />
                  <span>Configuration</span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <form onSubmit={handleGenerate} className="space-y-6">
                  <div className="space-y-2">
                    <label className="text-sm font-medium text-slate-700">
                      Description de l'image
                    </label>
                    <Textarea
                      placeholder="Décrivez l'image que vous souhaitez générer..."
                      value={prompt}
                      onChange={(e) => setPrompt(e.target.value)}
                      rows={4}
                      className="resize-none border-slate-200 focus:border-slate-400"
                    />
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="space-y-2">
                      <label className="text-sm font-medium text-slate-700">Modèle</label>
                      <Select value={model} onValueChange={setModel}>
                        <SelectTrigger className="border-slate-200">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="gpt-image-1">GPT Image-1 (Latest)</SelectItem>
                          <SelectItem value="dall-e-3">DALL-E 3</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>

                    <div className="space-y-2">
                      <label className="text-sm font-medium text-slate-700">Taille</label>
                      <Select value={size} onValueChange={setSize}>
                        <SelectTrigger className="border-slate-200">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="1024x1024">1024×1024 (Carré)</SelectItem>
                          <SelectItem value="1024x1792">1024×1792 (Portrait)</SelectItem>
                          <SelectItem value="1792x1024">1792×1024 (Paysage)</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>

                    <div className="space-y-2">
                      <label className="text-sm font-medium text-slate-700">Style</label>
                      <Select value={style} onValueChange={setStyle}>
                        <SelectTrigger className="border-slate-200">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="natural">Naturel</SelectItem>
                          <SelectItem value="vivid">Vif</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </div>

                  <Button
                    type="submit"
                    className="w-full h-12 bg-slate-800 hover:bg-slate-700"
                    disabled={loading}
                  >
                    {loading ? 'Génération en cours...' : 'Générer l\'image'}
                  </Button>
                </form>

                {loading && (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between text-sm text-slate-600">
                      <span>Génération en cours...</span>
                      <span>{Math.round(progress)}%</span>
                    </div>
                    <Progress value={progress} className="h-2" />
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="history" className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-medium text-slate-800">
                Vos images générées
              </h2>
              <Badge variant="outline" className="text-slate-600">
                {images.length} image(s)
              </Badge>
            </div>

            {images.length === 0 ? (
              <Card className="shadow-lg border-0 bg-white/80">
                <CardContent className="flex flex-col items-center justify-center py-12 text-center">
                  <ImageIcon className="w-12 h-12 text-slate-300 mb-4" />
                  <h3 className="text-lg font-medium text-slate-600 mb-2">
                    Aucune image générée
                  </h3>
                  <p className="text-slate-500">
                    Commencez par générer votre première image !
                  </p>
                </CardContent>
              </Card>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {images.map((image) => (
                  <Card key={image.id} className="shadow-lg border-0 bg-white/80 overflow-hidden">
                    <div className="aspect-square bg-slate-100">
                      <img
                        src={`data:image/png;base64,${image.image_base64}`}
                        alt={image.prompt}
                        className="w-full h-full object-cover"
                      />
                    </div>
                    <CardContent className="p-4 space-y-3">
                      <p className="text-sm text-slate-600 line-clamp-2">
                        {image.prompt}
                      </p>
                      <div className="flex items-center justify-between text-xs text-slate-500">
                        <span>{image.model}</span>
                        <span>{new Date(image.created_at).toLocaleString('fr-FR')}</span>
                      </div>
                      <Button
                        onClick={() => downloadImage(image.image_base64, image.prompt, image.id)}
                        className="w-full bg-slate-800 hover:bg-slate-700"
                        size="sm"
                      >
                        <Download className="w-4 h-4 mr-2" />
                        Télécharger
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
      <Toaster position="top-center" />
    </div>
  );
};

// Main App Component
function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <ImageGenerator />
              </ProtectedRoute>
            }
          />
          <Route path="/auth" element={<AuthRoute />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/auth" replace />;
};

const AuthRoute = () => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <Navigate to="/" replace /> : <AuthForm />;
};

export default App;