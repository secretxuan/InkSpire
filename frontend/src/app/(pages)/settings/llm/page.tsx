'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { ArrowLeft, Settings, Save, Trash2, CheckCircle } from 'lucide-react'

interface LLMConfig {
  id: number
  user_id: number
  provider_name: string
  base_url: string
  api_key: string
  model_name: string
  is_active: number
  created_at: string
  updated_at: string
}

export default function LLMSettingsPage() {
  const router = useRouter()
  const [config, setConfig] = useState<LLMConfig | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  const [formData, setFormData] = useState({
    provider_name: '',
    base_url: '',
    api_key: '',
    model_name: '',
  })

  // Popular API providers presets
  const presets = [
    {
      name: 'OpenAI',
      provider_name: 'OpenAI',
      base_url: 'https://api.openai.com/v1',
      model_name: 'gpt-4o',
    },
    {
      name: 'DeepSeek',
      provider_name: 'DeepSeek',
      base_url: 'https://api.deepseek.com/v1',
      model_name: 'deepseek-chat',
    },
    {
      name: 'Groq',
      provider_name: 'Groq',
      base_url: 'https://api.groq.com/openai/v1',
      model_name: 'llama3-70b-8192',
    },
    {
      name: 'Together AI',
      provider_name: 'Together',
      base_url: 'https://api.together.xyz/v1',
      model_name: 'mistralai/Mixtral-8x7B-Instruct-v0.1',
    },
  ]

  useEffect(() => {
    loadConfig()
  }, [])

  const loadConfig = async () => {
    try {
      setLoading(true)
      const data = await fetchLLMConfig()
      if (data) {
        setConfig(data)
        setFormData({
          provider_name: data.provider_name,
          base_url: data.base_url,
          api_key: data.api_key,
          model_name: data.model_name,
        })
      }
    } catch (err) {
      // Config doesn't exist yet, that's ok
      console.log('No LLM config found')
    } finally {
      setLoading(false)
    }
  }

  const fetchLLMConfig = async () => {
    try {
      const response = await fetch('/api/v1/users/llm-config', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      })
      if (response.ok) {
        return await response.json()
      }
      return null
    } catch {
      return null
    }
  }

  const handleSave = async () => {
    setSaving(true)
    setError(null)
    setSuccess(false)

    try {
      if (config) {
        // Update existing config
        await api.put('/users/llm-config', formData)
      } else {
        // Create new config
        await api.post('/users/llm-config', formData)
      }
      setSuccess(true)
      setTimeout(() => setSuccess(false), 3000)
      await loadConfig()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save configuration')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete your LLM configuration?')) {
      return
    }

    setSaving(true)
    setError(null)

    try {
      await api.delete('/users/llm-config')
      setConfig(null)
      setFormData({
        provider_name: '',
        base_url: '',
        api_key: '',
        model_name: '',
      })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete configuration')
    } finally {
      setSaving(false)
    }
  }

  const handlePreset = (preset: typeof presets[0]) => {
    setFormData({
      provider_name: preset.provider_name,
      base_url: preset.base_url,
      api_key: formData.api_key, // Keep existing API key
      model_name: preset.model_name,
    })
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-muted-foreground">Loading settings...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <button
            onClick={() => router.back()}
            className="flex items-center text-sm text-muted-foreground hover:text-foreground"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back
          </button>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-3xl mx-auto">
          {/* Page title */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold flex items-center gap-2">
              <Settings className="h-8 w-8" />
              LLM Configuration
            </h1>
            <p className="text-muted-foreground mt-2">
              Configure your custom LLM provider (OpenAI-compatible APIs only)
            </p>
          </div>

          {/* Info card */}
          <Card className="mb-6 border-blue-200 bg-blue-50 dark:bg-blue-950">
            <CardHeader>
              <CardTitle className="text-lg">How it works</CardTitle>
            </CardHeader>
            <CardContent className="text-sm space-y-2">
              <p>Configure any OpenAI-compatible API provider to use for novel generation:</p>
              <ul className="list-disc pl-5 space-y-1">
                <li><strong>Base URL:</strong> Your API endpoint (e.g., <code>https://api.openai.com/v1</code>)</li>
                <li><strong>API Key:</strong> Your service API key</li>
                <li><strong>Model:</strong> Model name (e.g., <code>gpt-4o</code>, <code>deepseek-chat</code>)</li>
              </ul>
              <p className="mt-2">Once configured, all AI generation will use your custom provider instead of the default.</p>
            </CardContent>
          </Card>

          {/* Presets */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>Quick Presets</CardTitle>
              <CardDescription>Choose a popular provider to auto-fill configuration</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {presets.map((preset) => (
                  <button
                    key={preset.name}
                    onClick={() => handlePreset(preset)}
                    className="p-3 border rounded-lg hover:bg-accent text-left transition-colors"
                  >
                    <div className="font-medium">{preset.name}</div>
                    <div className="text-xs text-muted-foreground mt-1">{preset.model_name}</div>
                  </button>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Configuration form */}
          <Card>
            <CardHeader>
              <CardTitle>Your Configuration</CardTitle>
              <CardDescription>
                {config ? 'Update your LLM configuration' : 'Create your LLM configuration'}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={(e) => { e.preventDefault(); handleSave(); }} className="space-y-4">
                {/* Provider Name */}
                <div>
                  <Label htmlFor="provider_name">Provider Name</Label>
                  <Input
                    id="provider_name"
                    value={formData.provider_name}
                    onChange={(e) => setFormData({ ...formData, provider_name: e.target.value })}
                    placeholder="e.g., OpenAI, DeepSeek, LocalLLM"
                    required
                  />
                </div>

                {/* Base URL */}
                <div>
                  <Label htmlFor="base_url">Base URL</Label>
                  <Input
                    id="base_url"
                    value={formData.base_url}
                    onChange={(e) => setFormData({ ...formData, base_url: e.target.value })}
                    placeholder="https://api.openai.com/v1"
                    required
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    Must include /v1 suffix for OpenAI-compatible APIs
                  </p>
                </div>

                {/* API Key */}
                <div>
                  <Label htmlFor="api_key">API Key</Label>
                  <Input
                    id="api_key"
                    type="password"
                    value={formData.api_key}
                    onChange={(e) => setFormData({ ...formData, api_key: e.target.value })}
                    placeholder="sk-..."
                    required
                  />
                </div>

                {/* Model Name */}
                <div>
                  <Label htmlFor="model_name">Model Name</Label>
                  <Input
                    id="model_name"
                    value={formData.model_name}
                    onChange={(e) => setFormData({ ...formData, model_name: e.target.value })}
                    placeholder="gpt-4o"
                    required
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    Exact model name as required by the API
                  </p>
                </div>

                {/* Success message */}
                {success && (
                  <div className="flex items-center gap-2 text-green-600 bg-green-50 p-3 rounded-md border border-green-200">
                    <CheckCircle className="h-4 w-4" />
                    <span>Configuration saved successfully!</span>
                  </div>
                )}

                {/* Error message */}
                {error && (
                  <div className="text-destructive bg-destructive/10 p-3 rounded-md border border-destructive/20">
                    {error}
                  </div>
                )}

                {/* Actions */}
                <div className="flex gap-4">
                  <Button type="submit" disabled={saving}>
                    {saving ? 'Saving...' : 'Save Configuration'}
                  </Button>
                  {config && (
                    <Button
                      type="button"
                      variant="destructive"
                      onClick={handleDelete}
                      disabled={saving}
                    >
                      <Trash2 className="h-4 w-4 mr-2" />
                      Delete
                    </Button>
                  )}
                </div>
              </form>
            </CardContent>
          </Card>

          {/* Current status */}
          {config && (
            <Card className="mt-6">
              <CardHeader>
                <CardTitle>Current Configuration</CardTitle>
              </CardHeader>
              <CardContent className="text-sm space-y-1">
                <div className="grid grid-cols-2 gap-2">
                  <div className="text-muted-foreground">Provider:</div>
                  <div>{config.provider_name}</div>
                  <div className="text-muted-foreground">Base URL:</div>
                  <div className="font-mono text-xs">{config.base_url}</div>
                  <div className="text-muted-foreground">Model:</div>
                  <div>{config.model_name}</div>
                  <div className="text-muted-foreground">Status:</div>
                  <div>{config.is_active ? 'Active' : 'Inactive'}</div>
                </div>
                <div className="text-xs text-muted-foreground mt-2">
                  Last updated: {new Date(config.updated_at).toLocaleString()}
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </main>
    </div>
  )
}
