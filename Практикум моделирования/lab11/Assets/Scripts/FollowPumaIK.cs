using UnityEngine;

public class FollowPumaIK : MonoBehaviour
{
    public Transform targetPuma;

    public Transform column;
    public Transform shoulder;
    public Transform elbow;
    public Transform wrist;

    public float rotateSpeed_sh = 25f;
    public float left_lim_sh = -85f;
    public float right_lim_sh = 85f;

    public float rotateSpeed_el = 25f;
    public float left_lim_el = -85f;
    public float right_lim_el = 85f;

    private float length_shoulder;
    private float length_elbow;

    void Start()
    {
        length_shoulder = Vector3.Distance(shoulder.position, elbow.position);
        length_elbow = Vector3.Distance(elbow.position, wrist.position);
    }

    private void FixedUpdate()
    {
        if (targetPuma == null || shoulder == null || elbow == null || wrist == null) return;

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

        // Плечо (ось Z: forward = вверх, back = вниз)
        if ((angleA - angleBetween0) < -1f)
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

        if ((angleA - angleBetween0) > 1f)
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
        if ((angleB - angleBetween1) < -1f)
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

        if ((angleB - angleBetween1) > 1f)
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
    }
}