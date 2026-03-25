export interface PublishPostInput {
  caption: string
  mediaUrl: string
  mediaType: 'IMAGE' | 'VIDEO' | 'CAROUSEL'
}

export interface PublishResult {
  igMediaId: string
  containerId: string
}

export class InstagramPublisher {
  private accessToken: string
  private igUserId: string
  private baseUrl = 'https://graph.facebook.com/v21.0'

  constructor(accessToken: string, igUserId: string) {
    this.accessToken = accessToken
    this.igUserId = igUserId
  }

  async publishPost(input: PublishPostInput): Promise<PublishResult> {
    const containerId = await this.createContainer(input)
    await this.pollContainerStatus(containerId, input.mediaType)
    const igMediaId = await this.publishContainer(containerId)
    return { igMediaId, containerId }
  }

  private async createContainer(input: PublishPostInput): Promise<string> {
    const params = new URLSearchParams({ caption: input.caption, access_token: this.accessToken })
    if (input.mediaType === 'IMAGE') params.append('image_url', input.mediaUrl)
    else if (input.mediaType === 'VIDEO') {
      params.append('video_url', input.mediaUrl)
      params.append('media_type', 'REELS')
    }

    const response = await fetch(`${this.baseUrl}/${this.igUserId}/media`, { method: 'POST', body: params })
    if (!response.ok) throw new Error(`Erro ao criar container: ${await response.text()}`)
    const data = (await response.json()) as { id: string }
    return data.id
  }

  private async pollContainerStatus(containerId: string, mediaType: 'IMAGE' | 'VIDEO' | 'CAROUSEL'): Promise<void> {
    const config = {
      IMAGE: { interval: 5000, maxAttempts: 12 },
      VIDEO: { interval: 15000, maxAttempts: 40 },
      CAROUSEL: { interval: 10000, maxAttempts: 18 }
    }
    const { interval, maxAttempts } = config[mediaType]
    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      await new Promise((resolve) => setTimeout(resolve, interval))
      const response = await fetch(`${this.baseUrl}/${containerId}?fields=status_code&access_token=${this.accessToken}`)
      if (!response.ok) throw new Error('Erro ao buscar status do container')
      const data = (await response.json()) as { status_code: string }
      if (data.status_code === 'FINISHED') return
      if (data.status_code === 'ERROR') throw new Error(`Container ${containerId} falhou no processamento`)
    }
    throw new Error(`Container ${containerId} timeout`) 
  }

  private async publishContainer(containerId: string): Promise<string> {
    const params = new URLSearchParams({ creation_id: containerId, access_token: this.accessToken })
    const response = await fetch(`${this.baseUrl}/${this.igUserId}/media_publish`, { method: 'POST', body: params })
    if (!response.ok) throw new Error(`Erro ao publicar container: ${await response.text()}`)
    const data = (await response.json()) as { id: string }
    return data.id
  }
}
