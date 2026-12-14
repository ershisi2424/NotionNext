import { isSearchIndexablePost } from '@/lib/site/search-index'

describe('public search eligibility', () => {
  const page = { title: '直播调色服务', slug: 'live-color', type: 'Post', status: 'Published' }
  it('keeps published content', () => {
    expect(isSearchIndexablePost(page)).toBe(true)
    expect(isSearchIndexablePost({ ...page, type: 'Page' })).toBe(true)
  })
  it.each([
    { status: 'Invisible' }, { password: 'private' }, { type: 'Menu' },
    { title: '空白文章' }, { title: 'EMPTY-ARTICLE' }, { title: '' }, { slug: '#contact' }
  ])('excludes nonpublic content: %o', changes => {
    expect(isSearchIndexablePost({ ...page, ...changes })).toBe(false)
  })
})
