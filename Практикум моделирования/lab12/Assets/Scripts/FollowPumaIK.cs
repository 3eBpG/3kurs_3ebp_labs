using UnityEngine;

public class FollowPumaIK : MonoBehaviour
{
    // массив точек (целей) и счётчик
    public Transform[] targetPoints;
    public int i = 0;

    // ссылки на скрипты захвата и зоны
    public GrabWrist gw;
    public GrabZone gz;

    // звенья манипулятора
    public Transform column;
    public Transform shoulder;
    public Transform elbow;
    public Transform wrist;

    // скорость и ограничения плеча
    public float rotateSpeed_sh = 25f;
    public float left_lim_sh = -85f;
    public float right_lim_sh = 85f;

    // скорость и ограничения локтя
    public float rotateSpeed_el = 25f;
    public float left_lim_el = -85f;
    public float right_lim_el = 85f;

    private float length_shoulder;
    private float length_elbow;
    private FollowPuma followPuma;

    void Start()
    {
        length_shoulder = Vector3.Distance(shoulder.position, elbow.position);
        length_elbow = Vector3.Distance(elbow.position, wrist.position);
        followPuma = GetComponentInParent<FollowPuma>();
    }

    private void FixedUpdate()
    {
        if (followPuma == null || !followPuma.movePath) return;
        if (targetPoints == null || targetPoints.Length == 0 || i >= targetPoints.Length) return;
        if (targetPoints[i] == null) return;

        // обновляем цель для колонны и для IK
        followPuma.targetPuma = targetPoints[i];
        Transform targetPuma = targetPoints[i];

        float angleA;
        float angleB;

        float length_target = Vector3.Distance(shoulder.position, targetPuma.position);
        if (length_target < 0.0001f) return;

        Vector3 target_temp_Pos = targetPuma.position;
        target_temp_Pos.y = shoulder.position.y;
        float angle_target = Vector3.SignedAngle(
            target_temp_Pos - shoulder.position,
            targetPuma.position - shoulder.position,
            Vector3.Cross(target_temp_Pos - shoulder.position, Vector3.up).normalized
        );

        if (length_shoulder + length_elbow < length_target)
        {
            angleA = -angle_target;
            angleB = 0f;
        }
        else
        {
            float cosAngle0 = ((length_target * length_target) + (length_shoulder * length_shoulder) - (length_elbow * length_elbow))
                              / (2f * length_target * length_shoulder);
            float angle0 = Mathf.Acos(Mathf.Clamp(cosAngle0, -1f, 1f)) * Mathf.Rad2Deg;

            float cosAngle1 = ((length_elbow * length_elbow) + (length_shoulder * length_shoulder) - (length_target * length_target))
                              / (2f * length_elbow * length_shoulder);
            float angle1 = Mathf.Acos(Mathf.Clamp(cosAngle1, -1f, 1f)) * Mathf.Rad2Deg;

            angleA = -(angle_target + angle0);
            angleB = 180f - angle1;
        }

        Vector3 elbow_temp_Pos = elbow.position;
        elbow_temp_Pos.y = shoulder.position.y;
        float angleBetween0 = Vector3.SignedAngle(
            elbow.position - shoulder.position,
            elbow_temp_Pos - shoulder.position,
            Vector3.Cross(elbow.position - shoulder.position, Vector3.up).normalized
        );

        float angleBetween1 = Vector3.SignedAngle(
            wrist.position - elbow.position,
            elbow.position - shoulder.position,
            Vector3.Cross(wrist.position - elbow.position, Vector3.up).normalized
        );

        float angleColumn = followPuma.angleColumn;
        float angleShoulder = angleA - angleBetween0;
        float angleElbow = angleB - angleBetween1;

        // Плечо (ось Z: forward = вверх, back = вниз)
        if (angleShoulder < -1f)
        {
            transform.Rotate(Vector3.forward * rotateSpeed_sh * Time.fixedDeltaTime, Space.Self);
            var _localRotation_sh = transform.localRotation;
            Vector3 anglesSh = _localRotation_sh.eulerAngles;

            if (anglesSh.z >= right_lim_sh && anglesSh.z < (360f + left_lim_sh) - 1f)
            {
                _localRotation_sh.eulerAngles = new Vector3(anglesSh.x, anglesSh.y, right_lim_sh);
                transform.localRotation = _localRotation_sh;
            }
        }

        if (angleShoulder > 1f)
        {
            transform.Rotate(Vector3.back * rotateSpeed_sh * Time.fixedDeltaTime, Space.Self);
            var _localRotation_sh = transform.localRotation;
            Vector3 anglesSh = _localRotation_sh.eulerAngles;

            if (anglesSh.z <= (360f + left_lim_sh) && anglesSh.z > right_lim_sh + 1f)
            {
                _localRotation_sh.eulerAngles = new Vector3(anglesSh.x, anglesSh.y, 360f + left_lim_sh);
                transform.localRotation = _localRotation_sh;
            }
        }

        // Локоть (ось Z: forward = вверх, back = вниз)
        Transform elbow_transform = elbow;
        if (angleElbow < -1f)
        {
            elbow_transform.Rotate(Vector3.forward * rotateSpeed_el * Time.fixedDeltaTime, Space.Self);
            var _localRotation_el = elbow_transform.localRotation;
            Vector3 anglesEl = _localRotation_el.eulerAngles;

            if (anglesEl.z >= right_lim_el && anglesEl.z < (360f + left_lim_el) - 1f)
            {
                _localRotation_el.eulerAngles = new Vector3(anglesEl.x, anglesEl.y, right_lim_el);
                elbow_transform.localRotation = _localRotation_el;
            }
        }

        if (angleElbow > 1f)
        {
            elbow_transform.Rotate(Vector3.back * rotateSpeed_el * Time.fixedDeltaTime, Space.Self);
            var _localRotation_el = elbow_transform.localRotation;
            Vector3 anglesEl = _localRotation_el.eulerAngles;

            if (anglesEl.z <= (360f + left_lim_el) && anglesEl.z > right_lim_el + 1f)
            {
                _localRotation_el.eulerAngles = new Vector3(anglesEl.x, anglesEl.y, 360f + left_lim_el);
                elbow_transform.localRotation = _localRotation_el;
            }
        }

        // Проверка достижения текущей целевой точки
        if (Mathf.Abs(angleColumn) <= 1f && Mathf.Abs(angleShoulder) <= 1.5f && Mathf.Abs(angleElbow) <= 1.5f)
        {
            // Если это последняя точка на обратном пути к зоне захвата
            if (i + 1 == targetPoints.Length && gw.isBackPath && !gw.isGrab)
            {
                gw.isBackPath = false;
                gz.isTargetExist = false;
                followPuma.movePath = false;
                return;
            }

            // Если это последняя точка при переносе детали — отпускаем её
            if (i + 1 == targetPoints.Length)
            {
                if (gw.isGrab && !gw.isBackPath)
                {
                    gw.isGrab = false;
                    gw.isBackPath = true;

                    if (gw.grabbedDetail != null)
                    {
                        gw.grabbedDetail.SetParent(null);
                        Rigidbody rb = gw.grabbedDetail.GetComponent<Rigidbody>();
                        if (rb != null) rb.isKinematic = false;
                        gw.grabbedDetail = null;
                    }

                    gw.DismissDetail();
                }
            }
            else
            {
                // Переключаемся на следующую точку маршрута
                i = i + 1;
                followPuma.angleColumn = 10f;
            }
        }
    }
}