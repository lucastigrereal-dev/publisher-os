import { integer, jsonb, pgEnum, pgTable, real, text, timestamp, uuid, varchar } from 'drizzle-orm/pg-core';
export const postStatusEnum = pgEnum('post_status', ['draft', 'scheduled', 'publishing', 'published', 'failed']);
export const postFormatEnum = pgEnum('post_format', ['single', 'carousel', 'reel', 'story']);
export const accountPlatformEnum = pgEnum('account_platform', ['instagram', 'tiktok', 'youtube', 'threads']);
export const socialAccounts = pgTable('social_accounts', {
    id: uuid('id').primaryKey().defaultRandom(),
    platform: accountPlatformEnum('platform').notNull(),
    name: varchar('name', { length: 100 }).notNull(),
    igUserId: varchar('ig_user_id', { length: 50 }),
    accessToken: text('access_token'),
    tokenExpiresAt: timestamp('token_expires_at', { withTimezone: true }),
    followersCount: integer('followers_count').default(0),
    createdAt: timestamp('created_at', { withTimezone: true }).defaultNow(),
    updatedAt: timestamp('updated_at', { withTimezone: true }).defaultNow()
});
export const posts = pgTable('posts', {
    id: uuid('id').primaryKey().defaultRandom(),
    accountId: uuid('account_id').notNull().references(() => socialAccounts.id),
    caption: text('caption'),
    mediaUrl: text('media_url'),
    mediaType: varchar('media_type', { length: 20 }),
    format: postFormatEnum('format').default('single'),
    status: postStatusEnum('status').default('draft'),
    scheduledAt: timestamp('scheduled_at', { withTimezone: true }),
    publishedAt: timestamp('published_at', { withTimezone: true }),
    igPostId: varchar('ig_post_id', { length: 50 }),
    igContainerId: varchar('ig_container_id', { length: 50 }),
    brandGuardScore: real('brand_guard_score'),
    hookType: varchar('hook_type', { length: 50 }),
    metadata: jsonb('metadata').default({}),
    createdAt: timestamp('created_at', { withTimezone: true }).defaultNow(),
    updatedAt: timestamp('updated_at', { withTimezone: true }).defaultNow()
});
//# sourceMappingURL=schema.js.map