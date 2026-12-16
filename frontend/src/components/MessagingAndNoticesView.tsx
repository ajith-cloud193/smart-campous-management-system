import React, { useEffect, useState } from 'react';
import { Megaphone, Pin, Send } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { Announcement } from '../types';

export const AnnouncementsView: React.FC = () => {
  const { user } = useAuth();
  const [items, setItems] = useState<Announcement[]>([]);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [priority, setPriority] = useState('normal');
  const [targetRole, setTargetRole] = useState('all');
  const [isPinned, setIsPinned] = useState(false);

  const load = async () => {
    const res = await api.get('/announcements?per_page=30');
    setItems(res.data.data || []);
  };

  useEffect(() => {
    load();
  }, []);

  const handlePublish = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/announcements', { title, content, priority, target_role: targetRole, is_pinned: isPinned });
    setTitle('');
    setContent('');
    setIsPinned(false);
    await load();
  };

  const canPublish = user?.role === 'faculty' || user?.role === 'admin';

  return (
    <div className="space-y-6">
      {canPublish && (
        <form onSubmit={handlePublish} className="glass-panel rounded-2xl p-5 space-y-3">
          <div className="flex items-center gap-2">
            <Megaphone className="w-4 h-4 text-cyan-400" />
            <h3 className="font-bold text-sm">Publish Campus Notice</h3>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <input
              className="input-field sm:col-span-1"
              placeholder="Announcement title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
            <select className="input-field" value={priority} onChange={(e) => setPriority(e.target.value)}>
              <option value="normal">Normal Priority</option>
              <option value="high">High Priority</option>
              <option value="urgent">Urgent Alert</option>
            </select>
            <select className="input-field" value={targetRole} onChange={(e) => setTargetRole(e.target.value)}>
              <option value="all">All Roles</option>
              <option value="student">Students Only</option>
              <option value="faculty">Faculty Only</option>
            </select>
          </div>
          <textarea
            className="input-field min-h-[80px]"
            placeholder="Write notice details..."
            value={content}
            onChange={(e) => setContent(e.target.value)}
            required
          />
          <div className="flex items-center justify-between">
            <label className="inline-flex items-center gap-2 text-xs">
              <input type="checkbox" checked={isPinned} onChange={(e) => setIsPinned(e.target.checked)} />
              Pin to top
            </label>
            <button type="submit" className="btn-primary text-xs">
              Publish Notice
            </button>
          </div>
        </form>
      )}

      <div className="space-y-3">
        {items.map((a) => (
          <div key={a.id} className="glass-card p-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                {a.is_pinned && <Pin className="w-4 h-4 text-amber-400" />}
                <h4 className="font-bold text-base">{a.title}</h4>
              </div>
              <span
                className={`text-[11px] px-2.5 py-0.5 rounded-full font-semibold uppercase ${
                  a.priority === 'urgent'
                    ? 'bg-rose-500/20 text-rose-400'
                    : a.priority === 'high'
                      ? 'bg-amber-500/20 text-amber-400'
                      : 'bg-cyan-500/15 text-cyan-400'
                }`}
              >
                {a.priority} • {a.target_role}
              </span>
            </div>
            <p className="text-sm text-slate-600 dark:text-slate-300 mt-2">{a.content}</p>
            <p className="text-[11px] text-slate-400 mt-3">
              Posted by {a.author_name} • {new Date(a.created_at).toLocaleDateString()}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
};

export const MessagesView: React.FC = () => {
  const { user } = useAuth();
  const [messages, setMessages] = useState<any[]>([]);
  const [contacts, setContacts] = useState<any[]>([]);
  const [recipientId, setRecipientId] = useState<number>(0);
  const [subjectLine, setSubjectLine] = useState('');
  const [body, setBody] = useState('');

  const load = async () => {
    const res = await api.get('/messages');
    const data = res.data.data;
    setMessages(data.messages || []);
    setContacts(data.contacts || []);
    if (!recipientId && data.contacts?.length > 0) {
      setRecipientId(data.contacts[0].id);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!recipientId) return;
    await api.post('/messages', { recipient_user_id: recipientId, subject_line: subjectLine, body });
    setSubjectLine('');
    setBody('');
    await load();
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <form onSubmit={handleSend} className="glass-panel rounded-2xl p-5 space-y-3 h-fit">
        <h3 className="font-bold text-sm">New Direct Message</h3>
        <div>
          <label className="block text-xs mb-1">Recipient</label>
          <select
            className="input-field"
            value={recipientId}
            onChange={(e) => setRecipientId(Number(e.target.value))}
          >
            {contacts.map((c) => (
              <option key={c.id} value={c.id}>
                {c.full_name} ({c.role})
              </option>
            ))}
          </select>
        </div>
        <input
          className="input-field"
          placeholder="Subject"
          value={subjectLine}
          onChange={(e) => setSubjectLine(e.target.value)}
          required
        />
        <textarea
          className="input-field min-h-[100px]"
          placeholder="Write your message..."
          value={body}
          onChange={(e) => setBody(e.target.value)}
          required
        />
        <button type="submit" className="btn-primary w-full">
          <Send className="w-4 h-4" /> Send Message
        </button>
      </form>

      <div className="lg:col-span-2 space-y-3">
        {messages.length === 0 ? (
          <div className="glass-panel rounded-2xl p-8 text-center text-sm text-slate-400">No messages yet.</div>
        ) : (
          messages.map((m) => (
            <div key={m.id} className="glass-card p-4">
              <div className="flex items-center justify-between text-xs text-slate-400">
                <span>
                  {m.sender_user_id === user?.id ? `To: ${m.recipient_name}` : `From: ${m.sender_name} (${m.sender_role})`}
                </span>
                <span>{new Date(m.created_at).toLocaleString()}</span>
              </div>
              <h4 className="font-bold text-sm mt-1">{m.subject_line}</h4>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 mt-1.5">{m.body}</p>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
