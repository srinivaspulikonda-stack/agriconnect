import { useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Send, MessageSquare } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import VerifiedBadge from '../../components/VerifiedBadge'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function MessagesPage() {
  const { user } = useAuth()
  const toast = useToast()
  const [searchParams, setSearchParams] = useSearchParams()
  const initialConvId = Number(searchParams.get('conversation') || 0)

  const [conversations, setConversations] = useState([])
  const [activeId, setActiveId] = useState(initialConvId || null)
  const [messages, setMessages] = useState([])
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(true)
  const [sending, setSending] = useState(false)
  const bottomRef = useRef(null)

  const loadConversations = async () => {
    try {
      const { data } = await api.get('/messages/conversations')
      setConversations(data || [])
      if (!activeId && data.length > 0) {
        setActiveId(data[0].id)
      }
    } catch {
      // ignore
    } finally {
      setLoading(false)
    }
  }

  const loadMessages = async (convId) => {
    if (!convId) return
    try {
      const { data } = await api.get(`/messages/conversations/${convId}/messages`)
      setMessages(data || [])
      setConversations((prev) =>
        prev.map((c) => (c.id === convId ? { ...c, unread_count: 0 } : c))
      )
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  useEffect(() => {
    loadConversations()
  }, [])

  useEffect(() => {
    if (!activeId) return
    loadMessages(activeId)
    const timer = setInterval(() => {
      loadMessages(activeId)
      loadConversations()
    }, 5000)
    return () => clearInterval(timer)
  }, [activeId])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length])

  const handleSend = async (e) => {
    e.preventDefault()
    if (!text.trim() || !activeId) return
    setSending(true)
    try {
      const { data } = await api.post(`/messages/conversations/${activeId}/messages`, {
        content: text.trim(),
      })
      setMessages((prev) => [...prev, data])
      setText('')
      loadConversations()
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSending(false)
    }
  }

  const activeConv = conversations.find((c) => c.id === activeId)

  if (loading) return <LoadingSpinner label="Loading messages..." />

  return (
    <div className="space-y-4">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Direct Messages</h2>
        <p className="text-sm text-slate-600">
          Communicate directly between farmers and customers about fresh produce and orders.
        </p>
      </div>

      <div className="agri-card overflow-hidden grid grid-cols-1 md:grid-cols-12 min-h-[540px]">
        {/* Conversation List */}
        <div className="md:col-span-4 border-b md:border-b-0 md:border-r border-slate-200 bg-slate-50/50 overflow-y-auto max-h-[540px]">
          {conversations.length === 0 ? (
            <div className="p-8 text-center text-slate-500 text-sm">
              <MessageSquare className="w-8 h-8 mx-auto mb-2 text-slate-300" />
              No conversations yet.
            </div>
          ) : (
            conversations.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => {
                  setActiveId(c.id)
                  setSearchParams({ conversation: String(c.id) })
                }}
                className={`w-full text-left p-4 border-b border-slate-100 transition-colors ${
                  activeId === c.id ? 'bg-green-50 border-l-4 border-l-green-700' : 'hover:bg-white'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-semibold text-sm text-slate-900 truncate">
                    {c.other_party_name}
                  </span>
                  {c.unread_count > 0 && (
                    <span className="px-2 py-0.5 rounded-full bg-green-700 text-white text-[10px] font-bold">
                      {c.unread_count}
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-[11px] uppercase font-bold text-slate-400">
                    {c.other_party_role}
                  </span>
                  {c.other_party_role === 'farmer' && c.farmer_is_verified && (
                    <VerifiedBadge isVerified compact />
                  )}
                </div>
                {c.product_name && (
                  <p className="text-[11px] text-green-700 font-medium truncate">
                    Product: {c.product_name}
                  </p>
                )}
                {c.last_message_preview && (
                  <p className="text-xs text-slate-500 truncate mt-1">{c.last_message_preview}</p>
                )}
              </button>
            ))
          )}
        </div>

        {/* Message Thread */}
        <div className="md:col-span-8 flex flex-col bg-white max-h-[540px]">
          {!activeConv ? (
            <div className="flex-1 flex items-center justify-center text-slate-400 text-sm p-8">
              Select a conversation to view messages.
            </div>
          ) : (
            <>
              <div className="p-4 border-b border-slate-200 flex items-center justify-between">
                <div>
                  <h3 className="font-display font-bold text-slate-900">{activeConv.other_party_name}</h3>
                  {activeConv.product_name && (
                    <p className="text-xs text-green-700 font-medium">
                      Inquiry regarding: {activeConv.product_name}
                    </p>
                  )}
                </div>
                {activeConv.other_party_role === 'farmer' && activeConv.farmer_is_verified && (
                  <VerifiedBadge isVerified compact />
                )}
              </div>

              <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-[#F8FAF7]">
                {messages.length === 0 ? (
                  <p className="text-center text-xs text-slate-400 py-8">
                    Start the conversation by sending a message below.
                  </p>
                ) : (
                  messages.map((m) => {
                    const isMine = m.sender_id === user?.id
                    return (
                      <div key={m.id} className={`flex ${isMine ? 'justify-end' : 'justify-start'}`}>
                        <div
                          className={`max-w-[78%] rounded-2xl px-4 py-2.5 text-sm shadow-sm ${
                            isMine
                              ? 'bg-green-700 text-white rounded-br-none'
                              : 'bg-white border border-slate-200 text-slate-800 rounded-bl-none'
                          }`}
                        >
                          <p className="whitespace-pre-wrap">{m.content}</p>
                          <p
                            className={`text-[10px] mt-1 ${
                              isMine ? 'text-green-100 text-right' : 'text-slate-400'
                            }`}
                          >
                            {new Date(m.created_at).toLocaleTimeString([], {
                              hour: '2-digit',
                              minute: '2-digit',
                            })}
                          </p>
                        </div>
                      </div>
                    )
                  })
                )}
                <div ref={bottomRef} />
              </div>

              <form onSubmit={handleSend} className="p-3 border-t border-slate-200 flex gap-2 bg-white">
                <input
                  type="text"
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  placeholder="Write your message..."
                  className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 text-sm focus:ring-2 focus:ring-green-600 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={sending || !text.trim()}
                  className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 disabled:opacity-50 text-white text-sm font-semibold"
                >
                  <Send className="w-4 h-4" />
                  Send
                </button>
              </form>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
