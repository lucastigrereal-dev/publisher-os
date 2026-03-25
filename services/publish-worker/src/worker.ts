import { Job, Worker } from 'bullmq'
import { eq } from 'drizzle-orm'

import { db } from './db/index.js'
import { socialAccounts, posts } from './db/schema.js'
import { InstagramPublisher } from './instagram/publisher.js'

const REDIS_URL = process.env.REDIS_URL || 'redis://redis:6379'
const QUEUE_NAME = 'instagram-publish'

interface PublishJobData {
  accountId: string
  postData: {
    id: string
    caption: string
    mediaUrl: string
    mediaType: 'IMAGE' | 'VIDEO' | 'CAROUSEL'
  }
}

const worker = new Worker<PublishJobData>(
  QUEUE_NAME,
  async (job: Job<PublishJobData>) => {
    const { accountId, postData } = job.data
    const account = await db.query.socialAccounts.findFirst({ where: eq(socialAccounts.id, accountId) })
    if (!account) throw new Error(`Account ${accountId} nao encontrada`)
    if (!account.accessToken) throw new Error(`Account ${accountId} sem access token`)

    const publisher = new InstagramPublisher(account.accessToken, account.igUserId!)
    await db.update(posts).set({ status: 'publishing' }).where(eq(posts.id, postData.id))

    try {
      const result = await publisher.publishPost({
        caption: postData.caption,
        mediaUrl: postData.mediaUrl,
        mediaType: postData.mediaType
      })

      await db.update(posts)
        .set({ status: 'published', publishedAt: new Date(), igPostId: result.igMediaId })
        .where(eq(posts.id, postData.id))

      return { success: true, igMediaId: result.igMediaId, postId: postData.id }
    } catch (error: any) {
      await db.update(posts)
        .set({ status: 'failed', metadata: { error: error.message, failedAt: new Date().toISOString() } })
        .where(eq(posts.id, postData.id))
      throw error
    }
  },
  {
    connection: { host: new URL(REDIS_URL).hostname, port: parseInt(new URL(REDIS_URL).port || '6379') },
    concurrency: 3,
    limiter: { max: 10, duration: 1000 }
  }
)

worker.on('completed', (job: Job<PublishJobData>) => console.log(`[Worker] Job ${job.id} concluido`))
worker.on('failed', (job: Job<PublishJobData> | undefined, error: Error) => console.error(`[Worker] Job ${job?.id} falhou:`, error.message))
worker.on('error', (error: Error) => console.error('[Worker] Erro no worker:', error))

console.log('Worker iniciado e aguardando jobs...')

export default worker
