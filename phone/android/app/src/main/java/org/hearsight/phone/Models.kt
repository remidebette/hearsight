// BTC and Beat This! through ONNX Runtime Android, from the ONNX files phone/export.py writes
// (pushed next to the app: see MainActivity). Two ways to run: ONNX Runtime's own CPU kernels, or its
// XNNPACK execution provider (Arm-tuned kernels, the CPU path LiteRT uses too).
package org.hearsight.phone

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import java.io.File
import java.nio.FloatBuffer

enum class Runtime(val label: String) { CPU1("ORT CPU, 1 thread"), CPU4("ORT CPU, 4 threads"), XNN4("XNNPACK, 4 threads") }

class Model(dir: File, name: String, val rt: Runtime) : AutoCloseable {
    private val env = OrtEnvironment.getEnvironment()
    private val session: OrtSession
    val input: String
    val shape: LongArray

    init {
        val opts = OrtSession.SessionOptions().apply {
            setOptimizationLevel(OrtSession.SessionOptions.OptLevel.ALL_OPT)
            when (rt) {
                Runtime.CPU1 -> setIntraOpNumThreads(1)
                Runtime.CPU4 -> setIntraOpNumThreads(4)
                // XNNPACK keeps its own threads; ONNX Runtime's are then best left at 1
                Runtime.XNN4 -> { setIntraOpNumThreads(1); addXnnpack(mapOf("intra_op_num_threads" to "4")) }
            }
        }
        session = env.createSession(File(dir, "$name.onnx").path, opts)
        input = session.inputNames.first()
        shape = (session.inputInfo[input]!!.info as ai.onnxruntime.TensorInfo).shape
    }

    /** x: the input, flat; returns every output, flat, in the model's order. */
    fun run(x: FloatArray): List<FloatArray> =
        OnnxTensor.createTensor(env, FloatBuffer.wrap(x), shape).use { t ->
            session.run(mapOf(input to t)).use { r ->
                r.map { (it.value as OnnxTensor).floatBuffer.let { b -> FloatArray(b.remaining()).also { a -> b.get(a) } } }
            }
        }

    override fun close() = session.close()
}
