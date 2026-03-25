import { Boom } from '@hapi/boom'
import makeWASocket, { DisconnectReason, useMultiFileAuthState, WASocket } from '@whiskeysockets/baileys'
import pino from 'pino'

class WhatsAppNotifier {
  private sock: WASocket | null = null
  private myJid: string
  private isConnected = false
  private queue: string[] = []

  constructor(phoneNumber: string) {
    const cleanNumber = phoneNumber.replace(/\D/g, '')
    this.myJid = `${cleanNumber}@s.whatsapp.net`
  }

  async connect() {
    const { state, saveCreds } = await useMultiFileAuthState('./whatsapp-session')
    this.sock = makeWASocket({ auth: state, logger: pino({ level: 'silent' }), printQRInTerminal: true })
    this.sock.ev.on('creds.update', saveCreds)
    this.sock.ev.on('connection.update', async (update: any) => {
      const { connection, lastDisconnect } = update
      if (connection === 'open') {
        this.isConnected = true
        while (this.queue.length > 0) await this._send(this.queue.shift()!)
      }
      if (connection === 'close') {
        this.isConnected = false
        const statusCode = (lastDisconnect?.error as Boom)?.output?.statusCode
        if (statusCode !== DisconnectReason.loggedOut) setTimeout(() => this.connect(), 5000)
      }
    })
  }

  async send(text: string): Promise<boolean> {
    if (!this.isConnected) {
      this.queue.push(text)
      return false
    }
    return this._send(text)
  }

  private async _send(text: string, attempt = 0): Promise<boolean> {
    if (!this.sock) return false
    try {
      await this.sock.sendMessage(this.myJid, { text })
      return true
    } catch {
      if (attempt < 3) {
        const delay = Math.pow(2, attempt) * 2000
        await new Promise((resolve) => setTimeout(resolve, delay))
        return this._send(text, attempt + 1)
      }
      return false
    }
  }

  async notifyPublished(postId: string, accountName: string) {
    await this.send(`✅ *Post Publicado!*\n\nConta: ${accountName}\nID: ${postId}`)
  }

  async notifyFailed(postId: string, error: string) {
    await this.send(`❌ *Falha na Publicacao*\n\nPost: ${postId}\nErro: ${error.slice(0, 200)}`)
  }
}

const phoneNumber = process.env.MY_WHATSAPP_NUMBER
export const whatsapp = phoneNumber ? new WhatsAppNotifier(phoneNumber) : null
if (whatsapp) {
  whatsapp.connect().catch(() => undefined)
}
