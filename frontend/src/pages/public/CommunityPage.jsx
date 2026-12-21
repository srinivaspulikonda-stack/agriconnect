import { useEffect, useState } from 'react'
import {
  Search,
  Heart,
  MessageCircle,
  Plus,
  AlertTriangle,
  Flag,
  Trash2,
  Edit3,
  Send,
  Image as ImageIcon,
  X,
} from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useLanguage } from '../../context/LanguageContext'
import { useToast } from '../../context/ToastContext'
import VerifiedBadge from '../../components/VerifiedBadge'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function CommunityPage({ embedded = false }) {
  const { user, isAuthenticated } = useAuth()
  const { t } = useLanguage()
  const toast = useToast()

  const [categories, setCategories] = useState([])
  const [posts, setPosts] = useState([])
  const [selectedCategory, setSelectedCategory] = useState('')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  // Post creation / edit modal
  const [showForm, setShowForm] = useState(false)
  const [editingPost, setEditingPost] = useState(null)
  const [postForm, setPostForm] = useState({ category_id: '', title: '', description: '', image_url: '' })
  const [uploadingImg, setUploadingImg] = useState(false)
  const [savingPost, setSavingPost] = useState(false)

  // Active discussion detail modal
  const [activePost, setActivePost] = useState(null)
  const [commentText, setCommentText] = useState('')
  const [replyParentId, setReplyParentId] = useState(null)

  const loadCategories = async () => {
    try {
      const { data } = await api.get('/community/categories')
      setCategories(data || [])
      if (data?.length > 0 && !postForm.category_id) {
        setPostForm((prev) => ({ ...prev, category_id: String(data[0].id) }))
      }
    } catch {
      // ignore
    }
  }

  const loadPosts = async (catId = selectedCategory, query = search) => {
    setLoading(true)
    try {
      const params = {}
      if (catId) params.category_id = Number(catId)
      if (query.trim()) params.search = query.trim()
      const { data } = await api.get('/community/posts', { params })
      setPosts(data || [])
    } catch {
      setPosts([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCategories()
    loadPosts('', '')
  }, [])

  const openPostDetail = async (postId) => {
    try {
      const { data } = await api.get(`/community/posts/${postId}`)
      setActivePost(data)
      setReplyParentId(null)
      setCommentText('')
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleImageUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploadingImg(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const { data } = await api.post('/community/upload-image', fd)
      setPostForm((prev) => ({ ...prev, image_url: data.image_url }))
      toast.success('Crop photo uploaded.')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setUploadingImg(false)
    }
  }

  const handleSavePost = async (e) => {
    e.preventDefault()
    setSavingPost(true)
    try {
      const payload = {
        category_id: Number(postForm.category_id),
        title: postForm.title.trim(),
        description: postForm.description.trim(),
        image_url: postForm.image_url || null,
      }
      if (editingPost) {
        await api.put(`/community/posts/${editingPost.id}`, payload)
        toast.success('Post updated.')
      } else {
        await api.post('/community/posts', payload)
        toast.success('Knowledge post published to the community!')
      }
      setShowForm(false)
      setEditingPost(null)
      setPostForm({ category_id: String(categories[0]?.id || ''), title: '', description: '', image_url: '' })
      loadPosts()
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSavingPost(false)
    }
  }

  const handleDeletePost = async (postId) => {
    if (!window.confirm('Delete this community post?')) return
    try {
      await api.delete(`/community/posts/${postId}`)
      toast.success('Post deleted.')
      if (activePost?.id === postId) setActivePost(null)
      loadPosts()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleToggleLike = async (postId) => {
    if (!isAuthenticated) {
      toast.info('Please log in to like discussions.')
      return
    }
    try {
      const { data } = await api.post(`/community/posts/${postId}/toggle-like`)
      setPosts((prev) =>
        prev.map((p) =>
          p.id === postId ? { ...p, liked_by_me: data.liked, likes_count: data.likes_count } : p
        )
      )
      if (activePost?.id === postId) {
        setActivePost((prev) => ({ ...prev, liked_by_me: data.liked, likes_count: data.likes_count }))
      }
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleReportPost = async (postId) => {
    if (!isAuthenticated) {
      toast.info('Please log in to report content.')
      return
    }
    const reason = window.prompt('Reason for reporting this post:')
    if (!reason || reason.trim().length < 3) return
    try {
      await api.post('/community/reports', {
        target_type: 'community_post',
        target_id: postId,
        reason: reason.trim(),
      })
      toast.success('Post reported to administrators.')
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleAddComment = async (e) => {
    e.preventDefault()
    if (!isAuthenticated) {
      toast.info('Please log in to participate in discussions.')
      return
    }
    if (!commentText.trim() || !activePost) return
    try {
      await api.post(`/community/posts/${activePost.id}/comments`, {
        content: commentText.trim(),
        parent_comment_id: replyParentId,
      })
      setCommentText('')
      setReplyParentId(null)
      await openPostDetail(activePost.id)
      loadPosts()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const selectedCatObj = categories.find((c) => String(c.id) === String(selectedCategory))
  const formCatObj = categories.find((c) => String(c.id) === String(postForm.category_id))

  const renderComment = (c, depth = 0) => (
    <div key={c.id} className={`${depth > 0 ? 'ml-6 pl-4 border-l-2 border-green-200' : ''} space-y-2`}>
      <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-1">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-xs text-slate-900">{c.author_name}</span>
            <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-slate-200 text-slate-700">
              {c.author_role}
            </span>
            {c.author_is_verified && <VerifiedBadge isVerified compact />}
          </div>
          <span className="text-[11px] text-slate-400">
            {new Date(c.created_at).toLocaleString()}
          </span>
        </div>
        <p className="text-sm text-slate-700">{c.content}</p>
        {isAuthenticated && (
          <button
            type="button"
            onClick={() => setReplyParentId(c.id)}
            className="text-xs font-semibold text-green-700 hover:underline mt-1.5"
          >
            Reply
          </button>
        )}
      </div>
      {c.replies?.map((r) => renderComment(r, depth + 1))}
    </div>
  )

  return (
    <div className={embedded ? 'space-y-6' : 'max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6'}>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl sm:text-3xl font-extrabold text-slate-900">
            {t.nav.community}
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Share crop disease observations, cultivation insights, organic practices, and farming solutions.
          </p>
        </div>

        {user?.role === 'farmer' && (
          <button
            type="button"
            onClick={() => {
              setEditingPost(null)
              setPostForm({
                category_id: String(categories[0]?.id || ''),
                title: '',
                description: '',
                image_url: '',
              })
              setShowForm(true)
            }}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold shadow-sm"
          >
            <Plus className="w-4 h-4" />
            Ask / Share Knowledge
          </button>
        )}
      </div>

      {/* Category Filter & Search */}
      <div className="agri-card p-4 space-y-3">
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search community discussions (e.g. tomato yellow spots, drip irrigation)..."
              className="w-full pl-10 pr-3.5 py-2.5 rounded-xl border border-slate-300 text-sm focus:ring-2 focus:ring-green-600 focus:outline-none"
            />
          </div>
          <button
            type="button"
            onClick={() => loadPosts(selectedCategory, search)}
            className="px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
          >
            {t.common.search}
          </button>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => {
              setSelectedCategory('')
              loadPosts('', search)
            }}
            className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-colors ${
              selectedCategory === ''
                ? 'bg-green-700 text-white'
                : 'bg-slate-100 text-slate-700 hover:bg-green-50'
            }`}
          >
            All Topics
          </button>
          {categories.map((cat) => (
            <button
              key={cat.id}
              type="button"
              onClick={() => {
                setSelectedCategory(String(cat.id))
                loadPosts(String(cat.id), search)
              }}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-colors ${
                String(selectedCategory) === String(cat.id)
                  ? 'bg-green-700 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-green-50'
              }`}
            >
              {cat.name}
            </button>
          ))}
        </div>
      </div>

      {/* Pesticide Disclaimer Banner */}
      {selectedCatObj?.requires_pesticide_disclaimer && (
        <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 flex items-start gap-3 text-amber-900">
          <AlertTriangle className="w-5 h-5 shrink-0 mt-0.5 text-amber-700" />
          <div className="text-sm">
            <p className="font-bold">{t.common.pesticideDisclaimerTitle}</p>
            <p className="mt-0.5">{t.common.pesticideDisclaimerText}</p>
          </div>
        </div>
      )}

      {/* Community Feed */}
      {loading ? (
        <LoadingSpinner label="Loading farmer discussions..." />
      ) : posts.length === 0 ? (
        <div className="agri-card p-12 text-center text-slate-600">
          No discussions found in this category yet.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {posts.map((post) => (
            <article key={post.id} className="agri-card p-5 flex flex-col justify-between space-y-4">
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2.5 min-w-0">
                    {post.author_profile_image_url ? (
                      <img
                        src={post.author_profile_image_url}
                        alt={post.author_name}
                        className="w-10 h-10 rounded-full object-cover border border-green-200"
                      />
                    ) : (
                      <div className="w-10 h-10 rounded-full bg-green-100 text-green-800 font-bold flex items-center justify-center shrink-0">
                        {post.author_name.charAt(0)}
                      </div>
                    )}
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="font-bold text-sm text-slate-900 truncate">
                          {post.author_name}
                        </span>
                        {post.author_is_verified && <VerifiedBadge isVerified compact />}
                      </div>
                      <p className="text-[11px] text-slate-500 truncate">
                        {post.author_location} • {new Date(post.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <span className="px-2.5 py-1 rounded-full bg-green-50 text-green-800 border border-green-200 text-xs font-semibold shrink-0">
                    {post.category_name}
                  </span>
                </div>

                <h2
                  onClick={() => openPostDetail(post.id)}
                  className="font-display font-bold text-lg text-slate-900 hover:text-green-700 cursor-pointer"
                >
                  {post.title}
                </h2>
                <p className="text-sm text-slate-600 line-clamp-3 whitespace-pre-line">
                  {post.description}
                </p>

                {post.requires_pesticide_disclaimer && (
                  <div className="p-2.5 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900 flex items-start gap-2">
                    <AlertTriangle className="w-4 h-4 shrink-0 text-amber-700 mt-0.5" />
                    <span>{t.common.pesticideDisclaimerText}</span>
                  </div>
                )}

                {post.image_url && (
                  <img
                    src={post.image_url}
                    alt={post.title}
                    onClick={() => openPostDetail(post.id)}
                    className="w-full h-52 object-cover rounded-xl border border-slate-200 cursor-pointer"
                  />
                )}
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <button
                    type="button"
                    onClick={() => handleToggleLike(post.id)}
                    className={`inline-flex items-center gap-1.5 text-sm font-semibold transition-colors ${
                      post.liked_by_me ? 'text-rose-600' : 'text-slate-600 hover:text-rose-600'
                    }`}
                  >
                    <Heart className={`w-4 h-4 ${post.liked_by_me ? 'fill-rose-600' : ''}`} />
                    {post.likes_count}
                  </button>
                  <button
                    type="button"
                    onClick={() => openPostDetail(post.id)}
                    className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-600 hover:text-green-700"
                  >
                    <MessageCircle className="w-4 h-4" />
                    {post.comments_count} Replies
                  </button>
                </div>

                <div className="flex items-center gap-1">
                  {user?.id === post.author_id && (
                    <>
                      <button
                        type="button"
                        onClick={() => {
                          setEditingPost(post)
                          setPostForm({
                            category_id: String(post.category_id),
                            title: post.title,
                            description: post.description,
                            image_url: post.image_url || '',
                          })
                          setShowForm(true)
                        }}
                        className="p-1.5 rounded-lg text-slate-500 hover:text-green-700 hover:bg-green-50"
                        title="Edit post"
                      >
                        <Edit3 className="w-4 h-4" />
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDeletePost(post.id)}
                        className="p-1.5 rounded-lg text-slate-500 hover:text-red-700 hover:bg-red-50"
                        title="Delete post"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </>
                  )}
                  <button
                    type="button"
                    onClick={() => handleReportPost(post.id)}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50"
                    title="Report post"
                  >
                    <Flag className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}

      {/* Create / Edit Modal */}
      {showForm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50">
          <div className="bg-white rounded-2xl max-w-xl w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex items-center justify-between">
              <h3 className="font-display font-bold text-xl text-slate-900">
                {editingPost ? 'Edit Community Post' : 'Create Knowledge Post'}
              </h3>
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-100"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleSavePost} className="space-y-4">
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">Category</label>
                <select
                  required
                  value={postForm.category_id}
                  onChange={(e) => setPostForm({ ...postForm, category_id: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
                >
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>

              {formCatObj?.requires_pesticide_disclaimer && (
                <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900">
                  <strong>Note:</strong> {t.common.pesticideDisclaimerText}
                </div>
              )}

              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">Post Title</label>
                <input
                  type="text"
                  required
                  minLength={5}
                  value={postForm.title}
                  onChange={(e) => setPostForm({ ...postForm, title: e.target.value })}
                  placeholder="e.g. Yellow spots appearing on my tomato plants"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">Description</label>
                <textarea
                  rows={4}
                  required
                  minLength={10}
                  value={postForm.description}
                  onChange={(e) => setPostForm({ ...postForm, description: e.target.value })}
                  placeholder="Describe the crop condition, symptoms, or farming question..."
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">
                  Crop Photograph (Optional)
                </label>
                <div className="flex items-center gap-3">
                  <label className="inline-flex items-center gap-2 px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold cursor-pointer hover:bg-slate-50">
                    <ImageIcon className="w-4 h-4 text-green-700" />
                    {uploadingImg ? 'Uploading...' : 'Upload Photo'}
                    <input type="file" accept="image/*" onChange={handleImageUpload} className="hidden" />
                  </label>
                  {postForm.image_url && (
                    <span className="text-xs text-green-700 font-semibold">Photo attached ✓</span>
                  )}
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold"
                >
                  {t.common.cancel}
                </button>
                <button
                  type="submit"
                  disabled={savingPost || uploadingImg}
                  className="px-5 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
                >
                  {savingPost ? 'Publishing...' : editingPost ? t.common.saveChanges : 'Publish Post'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Post Discussion Modal */}
      {activePost && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50">
          <div className="bg-white rounded-2xl max-w-2xl w-full p-6 space-y-5 max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex items-start justify-between gap-3">
              <div>
                <span className="inline-block px-2.5 py-0.5 rounded-full bg-green-100 text-green-800 text-xs font-bold mb-1">
                  {activePost.category_name}
                </span>
                <h3 className="font-display font-bold text-xl text-slate-900">{activePost.title}</h3>
                <p className="text-xs text-slate-500 mt-1">
                  Posted by {activePost.author_name} ({activePost.author_location})
                </p>
              </div>
              <button
                type="button"
                onClick={() => setActivePost(null)}
                className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-100"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {activePost.requires_pesticide_disclaimer && (
              <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900 flex items-start gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0 text-amber-700 mt-0.5" />
                <span>{t.common.pesticideDisclaimerText}</span>
              </div>
            )}

            <p className="text-sm text-slate-700 whitespace-pre-line">{activePost.description}</p>

            {activePost.image_url && (
              <img
                src={activePost.image_url}
                alt={activePost.title}
                className="w-full max-h-80 object-cover rounded-xl border border-slate-200"
              />
            )}

            <div className="border-t border-slate-200 pt-4 space-y-4">
              <h4 className="font-display font-bold text-base text-slate-900">
                Discussion ({activePost.comments_count})
              </h4>

              {isAuthenticated ? (
                <form onSubmit={handleAddComment} className="space-y-2">
                  {replyParentId && (
                    <div className="flex items-center justify-between text-xs bg-green-50 text-green-800 px-3 py-1.5 rounded-lg">
                      <span>Replying to a comment</span>
                      <button
                        type="button"
                        onClick={() => setReplyParentId(null)}
                        className="font-bold underline"
                      >
                        Cancel reply
                      </button>
                    </div>
                  )}
                  <div className="flex gap-2">
                    <input
                      type="text"
                      required
                      minLength={2}
                      value={commentText}
                      onChange={(e) => setCommentText(e.target.value)}
                      placeholder="Share your agricultural experience or suggestion..."
                      className="flex-1 px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
                    />
                    <button
                      type="submit"
                      className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
                    >
                      <Send className="w-4 h-4" />
                      Post
                    </button>
                  </div>
                </form>
              ) : (
                <p className="text-xs text-slate-500">Log in to add comments or replies.</p>
              )}

              <div className="space-y-3">
                {activePost.comments?.length === 0 ? (
                  <p className="text-sm text-slate-500">No comments yet. Be the first to help!</p>
                ) : (
                  activePost.comments.map((c) => renderComment(c))
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
