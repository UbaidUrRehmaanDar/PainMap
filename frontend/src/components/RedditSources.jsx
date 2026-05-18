import React, { useState } from "react"

export default function RedditSources({ sources }) {
  const [expanded, setExpanded] = useState(false)

  if (!sources || sources.length === 0) return null

  const visible = expanded ? sources : sources.slice(0, 5)

  return (
    <div className="reddit-sources-section animate-slide-up">
      <div className="reddit-sources-header">
        <div className="reddit-header-left">
          <span className="reddit-icon">🔗</span>
          <div>
            <h3 className="section-title" style={{ marginBottom: 2 }}>Reddit Source Evidence</h3>
            <p className="section-subtitle" style={{ marginBottom: 0 }}>
              {sources.length} real posts validated this market pain — ranked by upvotes. Click any post to view the original thread.
            </p>
          </div>
        </div>
        <span className="badge badge-orange font-accent">{sources.length} SOURCES</span>
      </div>

      <div className="reddit-posts-list">
        {visible.map((post, idx) => {
          // Build clean reddit URL - ensure it's always a full link
          const postUrl = post.url?.startsWith("http")
            ? post.url
            : `https://reddit.com${post.url || ""}`

          return (
            <a
              key={idx}
              href={postUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="reddit-post-card glassmorphic"
            >
              <div className="reddit-post-meta">
                <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                  <span className="reddit-subreddit font-accent">r/{post.subreddit}</span>
                  {post.post_id && (
                    <span className="reddit-post-id font-accent" style={{ opacity: 0.5, fontSize: "10px" }}>
                      #{post.post_id}
                    </span>
                  )}
                </div>
                <div className="reddit-post-stats">
                  <span className="reddit-stat">
                    <span className="stat-icon">▲</span> {post.score?.toLocaleString() ?? "—"}
                  </span>
                  <span className="reddit-stat">
                    <span className="stat-icon">💬</span> {post.comments?.toLocaleString() ?? "—"}
                  </span>
                </div>
              </div>
              <p className="reddit-post-title">
                {post.title || "View Reddit thread"}
              </p>
              <span className="reddit-link-hint font-accent">↗ open on reddit.com</span>
            </a>
          )
        })}
      </div>

      {sources.length > 5 && (
        <button
          onClick={() => setExpanded(!expanded)}
          className="reddit-expand-btn font-accent"
        >
          {expanded ? `▴ Show fewer sources` : `▾ Show all ${sources.length} sources`}
        </button>
      )}
    </div>
  )
}
