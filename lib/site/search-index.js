// Keep draft, protected and starter-template pages out of public search indexes.
export function isSearchIndexablePost(post, publishedStatus = 'Published') {
  if (!post || !['Post', 'Page'].includes(post.type) || post.status !== publishedStatus || post.password) return false
  const title = typeof post.title === 'string' ? post.title.trim() : ''
  const slug = typeof post.slug === 'string' ? post.slug.trim() : ''
  return Boolean(title && slug && !slug.startsWith('#') &&
    !/^(?:undefined|null|EMPTY-ARTICLE|空白文章|未发布文章|绑定成功测试|加锁文章)(?:\b|\s|，|-|$)/i.test(title))
}
