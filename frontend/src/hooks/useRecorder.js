import { useCallback, useEffect, useRef, useState } from 'react'

const MAX_RECORDING_MS = 15000

export function useRecorder({ onStop } = {}) {
  const [isRecording, setIsRecording] = useState(false)
  const [error, setError] = useState(null)

  const mediaRecorderRef = useRef(null)
  const streamRef = useRef(null)
  const chunksRef = useRef([])
  const timerRef = useRef(null)
  const onStopRef = useRef(onStop)

  useEffect(() => {
    onStopRef.current = onStop
  }, [onStop])

  const releaseStream = useCallback(() => {
    if (timerRef.current) {
      clearTimeout(timerRef.current)
      timerRef.current = null
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop())
      streamRef.current = null
    }
  }, [])

  useEffect(() => releaseStream, [releaseStream])

  const stop = useCallback(() => {
    const recorder = mediaRecorderRef.current
    if (recorder && recorder.state !== 'inactive') {
      recorder.stop()
    }
  }, [])

  const start = useCallback(async () => {
    setError(null)

    if (
      typeof navigator === 'undefined' ||
      !navigator.mediaDevices?.getUserMedia ||
      typeof MediaRecorder === 'undefined'
    ) {
      const err = new Error('unsupported')
      err.code = 'UNSUPPORTED'
      setError(err)
      throw err
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream
      chunksRef.current = []

      const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
        ? 'audio/webm;codecs=opus'
        : MediaRecorder.isTypeSupported('audio/webm')
          ? 'audio/webm'
          : ''

      const recorder = mimeType
        ? new MediaRecorder(stream, { mimeType })
        : new MediaRecorder(stream)

      mediaRecorderRef.current = recorder

      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          chunksRef.current.push(event.data)
        }
      }

      recorder.onstop = () => {
        const blobType = recorder.mimeType || 'audio/webm'
        const blob = new Blob(chunksRef.current, { type: blobType })
        chunksRef.current = []
        mediaRecorderRef.current = null
        releaseStream()
        setIsRecording(false)
        if (onStopRef.current) {
          onStopRef.current(blob)
        }
      }

      recorder.start()
      setIsRecording(true)

      timerRef.current = setTimeout(() => {
        if (recorder.state !== 'inactive') {
          recorder.stop()
        }
      }, MAX_RECORDING_MS)
    } catch (err) {
      releaseStream()
      setIsRecording(false)
      if (err?.name === 'NotAllowedError' || err?.name === 'PermissionDeniedError') {
        err.code = 'PERMISSION_DENIED'
      }
      setError(err)
      throw err
    }
  }, [releaseStream])

  return {
    isRecording,
    error,
    start,
    stop,
  }
}
