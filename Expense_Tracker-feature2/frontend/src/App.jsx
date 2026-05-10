import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  Upload, 
  PieChart as PieIcon, 
  BarChart as BarIcon, 
  DollarSign, 
  ShoppingBag, 
  Calendar,
  ChevronRight,
  Loader2,
  CheckCircle2,
  MessageSquare,
  Send
} from 'lucide-react';
import { 
  PieChart, Pie, Cell, ResponsiveContainer, Tooltip, 
  BarChart, Bar, XAxis, YAxis, CartesianGrid 
} from 'recharts';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE = "http://127.0.0.1:8080";

const App = () => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [transactions, setTransactions] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [uploadStatus, setUploadStatus] = useState(null);
  const [chatMessages, setChatMessages] = useState([
    { role: 'assistant', content: 'Hi! I can answer any questions about your last uploaded receipt. Just ask!' }
  ]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [txRes, analysisRes] = await Promise.all([
        axios.get(`${API_BASE}/transactions`),
        axios.get(`${API_BASE}/analysis`)
      ]);
      setTransactions(txRes.data);
      setAnalysis(analysisRes.data);
    } catch (err) {
      console.error("Error fetching data", err);
    }
  };

  const handleFileChange = (e) => {
    const selected = e.target.files[0];
    setFile(selected);
    if (selected) {
      const reader = new FileReader();
      reader.onloadend = () => setPreview(reader.result);
      reader.readAsDataURL(selected);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    setUploadStatus("Processing with AI Agents...");
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      await axios.post(`${API_BASE}/upload`, formData);
      setUploadStatus("Success! Transactions extracted.");
      setTimeout(() => {
        setUploadStatus(null);
        setFile(null);
        setPreview(null);
        fetchData();
      }, 2000);
    } catch (err) {
      if (err.response?.status === 503) {
        setUploadStatus(err.response.data.detail || "AI Agents are still warming up. Please wait 10 seconds.");
      } else if (err.response?.data?.detail) {
        setUploadStatus(err.response.data.detail);
      } else {
        setUploadStatus("Upload failed. Please check your connection and try again.");
      }
      console.error(err);
    }
 finally {
      setLoading(false);
    }
  };

  const handleChatSend = async () => {
    if (!chatInput.trim() || chatLoading) return;

    const userMsg = { role: 'user', content: chatInput };
    setChatMessages(prev => [...prev, userMsg]);
    setChatInput("");
    setChatLoading(true);

    try {
      const res = await axios.post(`${API_BASE}/chat`, { message: chatInput });
      setChatMessages(prev => [...prev, { role: 'assistant', content: res.data.response }]);
    } catch (err) {
      console.error("Chat error", err);
      setChatMessages(prev => [...prev, { role: 'assistant', content: "Error connecting to assistant." }]);
    } finally {
      setChatLoading(false);
    }
  };

  const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

  const categoryData = analysis ? Object.keys(analysis.category_breakdown).map(key => ({
    name: key,
    value: analysis.category_breakdown[key]
  })) : [];

  return (
    <div className="container">
      <header style={{ marginBottom: '3rem', textAlign: 'center' }}>
        <h1 style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>Agentic AI Expense Tracker</h1>
        <p style={{ color: 'var(--text-muted)' }}>OCR-powered intelligent financial assistant</p>
      </header>

      {/* Top Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1.5rem', marginBottom: '3rem' }}>
        <div className="glass" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <span style={{ color: 'var(--text-muted)' }}>Total Spending</span>
            <DollarSign size={20} color="var(--primary)" />
          </div>
          <h2 style={{ fontSize: '2rem' }}>Rs. {analysis?.total_spending || 0}</h2>
        </div>
        <div className="glass" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <span style={{ color: 'var(--text-muted)' }}>Transactions</span>
            <Calendar size={20} color="var(--accent)" />
          </div>
          <h2 style={{ fontSize: '2rem' }}>{analysis?.count || 0}</h2>
        </div>
        <div className="glass" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <span style={{ color: 'var(--text-muted)' }}>Top Category</span>
            <ShoppingBag size={20} color="#f59e0b" />
          </div>
          <h2 style={{ fontSize: '1.5rem' }}>
            {categoryData.length > 0 ? categoryData.sort((a,b) => b.value - a.value)[0].name : 'N/A'}
          </h2>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '3rem' }}>
        {/* Upload Section */}
        <div className="glass" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
          <h3>Upload Receipt</h3>
          <p style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', fontSize: '0.9rem' }}>JPG, PNG or PDF supported</p>
          
          <label style={{ 
            width: '100%', 
            height: '200px', 
            border: '2px dashed var(--border-glass)', 
            borderRadius: '12px', 
            display: 'flex', 
            flexDirection: 'column', 
            alignItems: 'center', 
            justifyContent: 'center',
            cursor: 'pointer',
            overflow: 'hidden',
            position: 'relative'
          }}>
            {!preview ? (
              <>
                <Upload size={40} color="var(--text-muted)" />
                <span style={{ marginTop: '1rem' }}>Click to select file</span>
              </>
            ) : (
              <img src={preview} alt="Preview" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            )}
            <input type="file" hidden onChange={handleFileChange} accept="image/*,application/pdf" />
          </label>

          <button 
            disabled={!file || loading}
            onClick={handleUpload}
            style={{
              marginTop: '1.5rem',
              width: '100%',
              padding: '1rem',
              borderRadius: '8px',
              border: 'none',
              backgroundColor: file ? 'var(--primary)' : '#334155',
              color: 'white',
              fontWeight: 'bold',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.5rem'
            }}
          >
            {loading ? <Loader2 className="animate-spin" /> : <ChevronRight />}
            {loading ? 'Processing...' : 'Process Invoice'}
          </button>
          
          {uploadStatus && (
            <p style={{ marginTop: '1rem', color: uploadStatus.includes('Success') ? 'var(--accent)' : 'var(--danger)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              {uploadStatus.includes('Success') && <CheckCircle2 size={16} />}
              {uploadStatus}
            </p>
          )}
        </div>

        {/* Chart Section */}
        <div className="glass" style={{ padding: '2rem', minHeight: '400px' }}>
          <h3>Spending by Category</h3>
          <div style={{ height: '300px', width: '100%', marginTop: '1rem', minWidth: '300px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={categoryData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {categoryData.length > 0 ? categoryData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  )) : <Cell fill="#334155" />}
                </Pie>
                <Tooltip 
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid var(--border-glass)', borderRadius: '8px' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          {categoryData.length === 0 && (
            <p style={{ textAlign: 'center', color: 'var(--text-muted)', marginTop: '1rem' }}>No data available yet</p>
          )}
        </div>
      </div>

      {/* Transaction Table */}
      <div className="glass" style={{ padding: '2rem', overflowX: 'auto' }}>
        <h3 style={{ marginBottom: '1.5rem' }}>Recent Transactions</h3>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border-glass)', textAlign: 'left' }}>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Date</th>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Merchant</th>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Category</th>
              <th style={{ padding: '1rem', color: 'var(--text-muted)' }}>Amount</th>
            </tr>
          </thead>
          <tbody>
            {transactions.map((tx) => (
              <tr key={tx.id} style={{ borderBottom: '1px solid var(--border-glass)' }}>
                <td style={{ padding: '1rem' }}>{tx.date}</td>
                <td style={{ padding: '1rem', fontWeight: '500' }}>{tx.merchant}</td>
                <td style={{ padding: '1rem' }}>
                  <span style={{ 
                    padding: '0.25rem 0.75rem', 
                    borderRadius: '999px', 
                    fontSize: '0.75rem',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    color: 'var(--primary)',
                    border: '1px solid var(--primary)'
                  }}>
                    {tx.category}
                  </span>
                </td>
                <td style={{ padding: '1rem', fontWeight: 'bold' }}>Rs. {tx.amount.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Chat Assistant */}
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass" 
        style={{ marginTop: '3rem', padding: '0' }}
      >
        <div style={{ padding: '1.5rem', borderBottom: '1px solid var(--border-glass)', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <MessageSquare size={24} color="var(--primary)" />
          <h3>Transaction Assistant</h3>
        </div>
        
        <div className="chat-container">
          {chatMessages.map((msg, idx) => (
            <div key={idx} className={`chat-bubble ${msg.role}`}>
              {msg.content}
            </div>
          ))}
          {chatLoading && (
            <div className="chat-bubble assistant" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Loader2 size={16} className="animate-spin" /> Thinking...
            </div>
          )}
        </div>

        <div className="chat-input-wrapper">
          <input 
            type="text" 
            className="chat-input" 
            placeholder="Ask something about the last invoice..." 
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleChatSend()}
          />
          <button 
            onClick={handleChatSend}
            disabled={chatLoading || !chatInput.trim()}
            style={{
              padding: '0.75rem 1.25rem',
              borderRadius: '8px',
              border: 'none',
              backgroundColor: 'var(--primary)',
              color: 'white',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            <Send size={18} />
          </button>
        </div>
      </motion.div>
    </div>
  );
};

export default App;
